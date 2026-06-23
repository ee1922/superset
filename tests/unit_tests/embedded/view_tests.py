# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
from unittest.mock import MagicMock, patch

import pytest
from werkzeug.exceptions import Forbidden, NotFound


@patch("superset.embedded.view.is_feature_enabled")
def test_embedded_view_aborts_404_when_feature_disabled(
    mock_feature_enabled: MagicMock,
) -> None:
    mock_feature_enabled.return_value = False
    from superset.embedded.view import EmbeddedView

    view = EmbeddedView()
    with pytest.raises(NotFound):
        view.embedded("some-uuid")


@patch("superset.embedded.view.EmbeddedDashboardDAO")
@patch("superset.embedded.view.is_feature_enabled")
def test_embedded_view_aborts_404_when_dashboard_not_found(
    mock_feature_enabled: MagicMock,
    mock_dao: MagicMock,
) -> None:
    mock_feature_enabled.return_value = True
    mock_dao.find_by_id.return_value = None
    from superset.embedded.view import EmbeddedView

    view = EmbeddedView()
    with pytest.raises(NotFound):
        view.embedded("nonexistent-uuid")


@patch("superset.embedded.view.login_user")
@patch("superset.embedded.view.same_origin")
@patch("superset.embedded.view.EmbeddedDashboardDAO")
@patch("superset.embedded.view.is_feature_enabled")
def test_embedded_view_aborts_403_when_referrer_not_allowed(
    mock_feature_enabled: MagicMock,
    mock_dao: MagicMock,
    mock_same_origin: MagicMock,
    mock_login_user: MagicMock,
) -> None:
    from flask import Flask

    mock_feature_enabled.return_value = True
    mock_embedded = MagicMock()
    mock_embedded.allowed_domains = ["https://allowed.example.com"]
    mock_dao.find_by_id.return_value = mock_embedded
    mock_same_origin.return_value = False

    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test"  # noqa: S105

    from superset.embedded.view import EmbeddedView

    view = EmbeddedView()
    with app.test_request_context(headers={"Referer": "https://evil.example.com"}):
        with pytest.raises(Forbidden):
            view.embedded("valid-uuid")


@patch("superset.embedded.view.login_user")
@patch("superset.embedded.view.same_origin")
@patch("superset.embedded.view.EmbeddedDashboardDAO")
@patch("superset.embedded.view.is_feature_enabled")
def test_embedded_view_aborts_403_for_invalid_sec_fetch_dest(
    mock_feature_enabled: MagicMock,
    mock_dao: MagicMock,
    mock_same_origin: MagicMock,
    mock_login_user: MagicMock,
) -> None:
    from flask import Flask

    mock_feature_enabled.return_value = True
    mock_embedded = MagicMock()
    mock_embedded.allowed_domains = []
    mock_dao.find_by_id.return_value = mock_embedded

    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test"  # noqa: S105

    from superset.embedded.view import EmbeddedView

    view = EmbeddedView()
    with app.test_request_context(headers={"Sec-Fetch-Dest": "script"}):
        with pytest.raises(Forbidden):
            view.embedded("valid-uuid")
