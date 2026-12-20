# SPDX-License-Identifier: AGPL-3.0-or-later
# Minimal stub of boto3 (Apache-2.0): client("s3", ...) and the S3 calls the in-house apps' tests make.
from typing import Literal, TypedDict

class _Object(TypedDict, total=False):
	Key: str

class _Body:
	def read(self) -> bytes: ...

class _ListObjectsV2(TypedDict, total=False):
	Contents: list[_Object]

class _GetObject(TypedDict):
	Body: _Body

class S3Client:
	def create_bucket(self, *, Bucket: str) -> dict[str, object]: ...
	def list_objects_v2(self, *, Bucket: str, Prefix: str = ...) -> _ListObjectsV2: ...
	def get_object(self, *, Bucket: str, Key: str) -> _GetObject: ...

def client(
	service_name: Literal["s3"],
	region_name: str | None = ...,
	endpoint_url: str | None = ...,
	aws_access_key_id: str | None = ...,
	aws_secret_access_key: str | None = ...,
) -> S3Client: ...
