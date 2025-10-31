from fcntl import FASYNC
from dotenv import load_dotenv
from fastapi import FastAPI
import os
import requests
import gradio as gr
from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import FastAPI, Depends, Request
from starlette.config import Config
from starlette.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse, JSONResponse
from tools_provider import ToolsProvider
from me import Me


load_dotenv(override=True)

# Replace these with your own OAuth settings
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
SECRET_KEY = os.getenv('SECRET_KEY')
MY_NAME = "Anderson Nishihara"


CUSTOM_PATH = "/chat"

config_data = {'GOOGLE_CLIENT_ID': GOOGLE_CLIENT_ID, 'GOOGLE_CLIENT_SECRET': GOOGLE_CLIENT_SECRET}
starlette_config = Config(environ=config_data)
oauth = OAuth(starlette_config)
oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'},
)

ALLOW_PREFIXES = [
    "/login", "/auth", "/favicon",
]
ALLOW_CHAT_EXACT = [CUSTOM_PATH, f"{CUSTOM_PATH}/"]
ALLOW_CHAT_PARTIAL = [
    f"{CUSTOM_PATH}/config",
    f"{CUSTOM_PATH}/static/",
    f"{CUSTOM_PATH}/theme.css",
    f"{CUSTOM_PATH}/gradio_api/info",
    f"{CUSTOM_PATH}/gradio_api/heartbeat/",
]


app = FastAPI()

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        p = request.url.path
        if any(p.startswith(a) for a in (ALLOW_PREFIXES + ALLOW_CHAT_PARTIAL)):
            return await call_next(request)

        if p.startswith(CUSTOM_PATH):
            user = request.session.get("user")
            if not user:
                # API endpoints should get JSON 401, pages get redirect
                is_api = p.startswith(f"{CUSTOM_PATH}/gradio_api/") or p.startswith(f"{CUSTOM_PATH}/queue/")
                if is_api:
                    return JSONResponse({"error": "unauthorized"}, status_code=401)
                return RedirectResponse("/login-google", status_code=302)

        return await call_next(request)

app.add_middleware(AuthMiddleware)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    same_site="none",
    https_only=True,
    session_cookie="app_session",
)

# Dependency to get the current user
def get_user(request: Request):
    user = request.session.get('user')
    if user:
        return user['name']
    return None


@app.get('/')
def public(user: dict = Depends(get_user)):
    if user:
        return RedirectResponse(url=CUSTOM_PATH)
    else:
        return RedirectResponse(url='/login-google')

@app.route('/logout')
async def logout(request: Request):
    request.session.pop('user', None)
    return RedirectResponse(url='/')

@app.route('/login')
async def login(request: Request):
    redirect_uri = request.url_for('auth')
    # If your app is running on https, you should ensure that the
    # `redirect_uri` is https
    from urllib.parse import urlparse, urlunparse
    redirect_uri = urlunparse(urlparse(str(redirect_uri))._replace(scheme='https'))
    return await oauth.google.authorize_redirect(request, redirect_uri)

@app.route('/auth')
async def auth(request: Request):
    try:
        access_token = await oauth.google.authorize_access_token(request)
    except OAuthError:
        return RedirectResponse(url='/')
    request.session['user'] = dict(access_token)["userinfo"]
    return RedirectResponse(url='/')

with gr.Blocks() as login:
    gr.Markdown("# Login with Google. You can then ask and learn more about me.")
    gr.Button("Login with Google", link="/login")
    gr.Markdown("> We need to protect the APIs from abuse, that's why we require sigining in by Google Account.")

app = gr.mount_gradio_app(app, login, path="/login-google")


# Create an instance of ToolsProvider and Me
tools_provider = ToolsProvider()
me = Me(tools_provider,name=MY_NAME)
initial_message = [{"role": "assistant", "content": f"Hello! I am {MY_NAME}, an experienced Software Enginner with a passion to use tech in order to solve real problems. You can ask me anything related to my career, background, skills and experience."}] 

with gr.Blocks(fill_height=True, css=".gradio-container{height:100vh!important}") as chat_app:
    gr.ChatInterface(
        fn=me.chat,
        chatbot=gr.Chatbot(value=initial_message, type="messages"),
        title=f"Chat with {MY_NAME}",
    )

app = gr.mount_gradio_app(app, chat_app, path=CUSTOM_PATH)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=7860) # expected port on HF