# functions for saving a Flatland environment as various file types

from flatland.utils.rendertools import RenderTool, AgentRenderVariant
from .rendering import set_cell_size
import pickle

def save_lp(env, file_name, file_location):
    """ 
    save the clingo representation as an .lp file to be loaded later 
    """
    with open(f"{file_location}lp/{file_name}.lp", "w") as f:
        f.write(env)


def save_png(env, file_name, file_location):
    """ 
    visually render a given environment and save image to file
    """
    DO_RENDERING = True    
    env_renderer = RenderTool(env, gl="PILSVG")
    set_cell_size(env_renderer)
    env_renderer.reset()

    if env_renderer is not None:
        env_renderer.render_env(show=True, show_inactive_agents=True, show_observations=False, show_predictions=False, show_rowcols=True)
        env_renderer.gl.save_image(f"{file_location}png/{file_name}.png")
        env_renderer.reset()


def save_pkl(env, file_name, file_location):
    """ 
    save a given rail environment metadata as a pickle file to be loaded later 
    """
    pickle.dump(env, open(f"{file_location}pkl/{file_name}.pkl", "wb"))