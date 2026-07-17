import os
import eel

from engine.features import *    
from engine.command import *

def start():
    # Resolve the www directory dynamically relative to this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    www_dir = os.path.join(current_dir, "www")
    eel.init(www_dir)
    
    playAssistantSound()

    os.system('start msedge.exe --app="http://localhost:8000/index.html"')
    
    eel.start('index.html', mode=None, host='localhost', block=True)
