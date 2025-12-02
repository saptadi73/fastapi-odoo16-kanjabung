from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OURL: str = "http://localhost:8069"
    ODATABASE: str = "konsolidasi"
    OUSERNAME: str = "admin"
    OPASSWORD: str = "admin"
    ENDPOINT: str = ""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ENDPOINT = f"{self.OURL}/jsonrpc"
