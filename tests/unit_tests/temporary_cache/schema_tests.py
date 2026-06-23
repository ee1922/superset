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
import pytest
from marshmallow import ValidationError

from superset.temporary_cache.schemas import (
    TemporaryCachePostSchema,
    TemporaryCachePutSchema,
)


def test_temporary_cache_post_schema_with_valid_json() -> None:
    result = TemporaryCachePostSchema().load({"value": '{"key": "val"}'})
    assert result["value"] == '{"key": "val"}'


def test_temporary_cache_post_schema_with_json_array() -> None:
    result = TemporaryCachePostSchema().load({"value": "[1, 2, 3]"})
    assert result["value"] == "[1, 2, 3]"


def test_temporary_cache_post_schema_with_invalid_json() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePostSchema().load({"value": "not valid json"})


def test_temporary_cache_post_schema_missing_value() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePostSchema().load({})


def test_temporary_cache_post_schema_with_null_value() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePostSchema().load({"value": None})


def test_temporary_cache_put_schema_with_valid_json() -> None:
    result = TemporaryCachePutSchema().load({"value": '{"updated": true}'})
    assert result["value"] == '{"updated": true}'


def test_temporary_cache_put_schema_with_invalid_json() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePutSchema().load({"value": "{bad json"})


def test_temporary_cache_put_schema_missing_value() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePutSchema().load({})


def test_temporary_cache_put_schema_with_null_value() -> None:
    with pytest.raises(ValidationError):
        TemporaryCachePutSchema().load({"value": None})


def test_temporary_cache_post_schema_with_json_string() -> None:
    result = TemporaryCachePostSchema().load({"value": '"hello"'})
    assert result["value"] == '"hello"'


def test_temporary_cache_post_schema_with_json_number() -> None:
    result = TemporaryCachePostSchema().load({"value": "42"})
    assert result["value"] == "42"
