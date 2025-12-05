from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from utils import decode_token
from fastapi import HTTPException,status,Request

class TokenBearer(HTTPBearer):
    def __init__(self, *, bearerFormat = None, scheme_name = None, description = None, auto_error = True):
        super().__init__(bearerFormat=bearerFormat, scheme_name=scheme_name, description=description, auto_error=auto_error)
    
    async def __call__(self, request:Request) -> HTTPAuthorizationCredentials:
        creds =  await super().__call__(request)
        token = creds.credentials
        token_data = decode_token(token)
        if token_data is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Token Invalid")
        self.verify_token(token_data)
        return token_data
    
    def verify_token(token_data):
        raise NotImplementedError("Please Override method in sub class")
    
class AccessTokenBearer(TokenBearer):
    def verify_token(self,token_data):
        if token_data['refresh']:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Access Token is required")

class RefreshTokenBearer(TokenBearer):
    def verify_token(self,token_data):
        if not token_data['refresh']:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Access Token is required")