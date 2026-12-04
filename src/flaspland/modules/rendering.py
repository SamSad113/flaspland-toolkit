"""
Custom rendering extensions for Flatland.

Assigns train colors based on their speed.
The installed Flatland package remains unchanged.
"""

from __future__ import annotations

import math


# Maps the number of rounds required per cell
# to an index in Flatland's existing agent color palette.
#
# Flatland's default palette:
# 0 = red
# 5 = blue
# 9 = green
# 13 = orange
# 2 = purple

SPEED_COLOR_INDEX = {
    1: 9,
    2: 0,
    3: 5,
    4: 13,
    5: 2,
}


def install_speed_colors(env_renderer, env) -> None:
    """
    Modify the existing PILSVG renderer so that train colors
    depend on their maximum speed instead of their agent ID.

    The original rendering functionality is preserved.
    """

    gl = env_renderer.gl

    # Calculate the Clingo speed for each agent.
    # Example: Flatland speed 0.5 -> Clingo speed 2.
    agent_speeds = {}

    for agent_idx, agent in enumerate(env.agents):
        if agent is None:
            continue

        speed = float(agent.speed_counter.max_speed)

        if speed <= 0:
            raise ValueError(
                f"Invalid speed for agent {agent_idx}: {speed}"
            )

        clingo_speed = 1.0 / speed
        rounds_per_cell = round(clingo_speed)

        if not math.isclose(
            clingo_speed,
            rounds_per_cell,
            rel_tol=1e-6,
            abs_tol=1e-6,
        ):
            raise ValueError(
                f"Agent {agent_idx} has an unsupported speed: {speed}. "
                f"Expected a reciprocal of a positive integer."
            )

        agent_speeds[agent_idx] = rounds_per_cell

    # Save the original Flatland rendering method.
    original_set_agent_at = gl.set_agent_at

    # Replace the original color selection with speed-based selection.
    def set_agent_at(
        agent_idx,
        row,
        col,
        in_direction,
        out_direction,
        is_selected,
        rail_grid=None,
        show_debug=False,
        clear_debug_text=True,
        malfunction=False,
    ):
        rounds_per_cell = agent_speeds.get(agent_idx)

        if rounds_per_cell is None:
            color_idx = agent_idx % gl.n_agent_colors
        else:
            color_idx = SPEED_COLOR_INDEX.get(
                rounds_per_cell,
                (rounds_per_cell - 1) % gl.n_agent_colors,
            )

        # PILSVG selects the train sprite color using:
        # agent_idx % self.n_agent_colors
        #
        # We pass the desired palette index instead.
        return original_set_agent_at(
            color_idx,
            row,
            col,
            in_direction,
            out_direction,
            is_selected,
            rail_grid=rail_grid,
            show_debug=show_debug,
            clear_debug_text=clear_debug_text,
            malfunction=malfunction,
        )

    # Install our replacement method.
    gl.set_agent_at = set_agent_at