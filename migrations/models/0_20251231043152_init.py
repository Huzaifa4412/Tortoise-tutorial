from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "user" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(255) NOT NULL,
    "email" VARCHAR(255) NOT NULL UNIQUE,
    "password" VARCHAR(255) NOT NULL,
    "is_verified" BOOL NOT NULL DEFAULT False,
    "join_date" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztll1v2jAUhv8K4opJXVUY/dDugDKVqcBEwza1qiKTmODh2GnsjKKK/z4fJ8FJCKhIRW"
    "slrkje8x77nAfH9kvV5y6m4nQscFj9WnmpMuRj9ZDTTypVFARGBUGiCdXGKHVMhAyRI5U2"
    "RVRgJblYOCEJJOFMqSyiFETuKCNhnpEiRp4ibEvuYTnTdTw8KpkwFz9jkb4Gc3tKMHVzZR"
    "IX5ta6LZeB1npMftNGmG1iO5xGPjPmYClnnK3dhElQPcxwiCSG4WUYQflQXdJl2lFcqbHE"
    "JWZyXDxFEZWZdl/JwOEM+KlqhG7Qg1k+N+rNy+bVl4vmlbLoStbK5Spuz/QeJ2oCA6u60n"
    "EkUezQGA03/btBrjNDYTm61F+Ap0ouwktR7aKXCgafWTJvxM9HzzbFzJMzgHZ+voPWz9ao"
    "c9Ma1ZTrE3TD1TKO1/YgCTXiGCA1CLGPCN2H4TrhbSAefAkeHmGAhFjwsOQb3k4xm3NcjW"
    "YjFPZfHBI1YgnNNucUI7ZlV8xnFphOVOqhoO57ThSo7oDYHg5voWpfiCeqhZ5VgDnut7uj"
    "Wl0zViYicXbnNGD/cMJstY+WbJfXSpXEx+Vcc4kFqm6SeZo+vNN1G2LkDhldJrvLDuJWr9"
    "+9s1r9Hzns1y2rC5GGVpcFtXZRWOHrQSq/etZNBV4r98NBVxPkQnqhntH4rPsq1IQiyW3G"
    "FzZyMxthqqZgVnCLmM4z5yEIE+TMFyh07Y0Ib/Bt3s2Q3/CLCmLI038LwIUykztVS31tzq"
    "zstpVEdt63kPEcb1wf6Mal9lgBJe1x1GVSjifdGiR8GntATOwfE2D97OwVAJVrK0AdywNU"
    "M0ocf4N5iN/vhoNyiJmUAsgxUw0+uMSRJxVKhHx8n1h3UISuc4dWCq/Wb/0ucu3cDtvF0w"
    "gGaCvG//V4Wf0DaXgHAA=="
)
