from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env", env_file_encoding="utf-8") #.env is the file where the environment variables are stored, utf-8 is the encoding of the file
    secret_key: SecretStr # SecretStr is a type of string that is used to store sensitive information, such as passwords or API keys. It is used to prevent the sensitive information from being accidentally exposed in logs or error messages.
    algorithm: str ="HS256" # HS256 is a symmetric encryption algorithm used for signing JWT tokens
    access_token_expire_minutes: int = 30 # The number of minutes after which the access token will expire

settings = settings() #type: ignore[call-arg]



