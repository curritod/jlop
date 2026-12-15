#------------------------------------------
# Example figures for the jlop README: the same template plot in a few
# styles, each with one of the jlop colour cycles
#
# Author  : D. C. Ribeiro
# Created : December 2026
#------------------------------------------

import os

import numpy as np
import matplotlib.pyplot as plt
import jlop

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')
os.makedirs(OUT, exist_ok=True)

# (style, colour cycle, take the colours from the end of the list) of
# each README figure. sunset runs light to dark, so its end keeps lines
# and points visible on white.
FIGURES = [
    ('modern',  'gravipy',        False),
    ('classic', 'sunset',         True),
    ('idl',     'gravipy_pastel', True),
]

#####################################
# Mock data (fixed seed, same for every style)
#####################################

rng = np.random.default_rng(42)

def model(t, tau):
    return np.exp(-t / tau) * np.cos(2 * np.pi * t / 3.0)

t = np.linspace(0, 10, 400)
t_obs = np.sort(rng.uniform(0.2, 9.8, 18))
f_err = np.full(t_obs.size, 0.06)
f_obs = model(t_obs, 4.0) + rng.normal(0, f_err)

#####################################
# Template plot
#####################################

def template_plot(style, cycle, from_end=False):
    jlop.set_style(style)
    colors = jlop.set_colorcycle(cycle)
    if from_end:
        colors = colors[::-1]
    c_model, c_env, c_data = colors[0], colors[1], colors[2]

    fig, ax = plt.subplots(figsize=(3.375, 2.5))

    # Model family as a band, two reference models as lines
    ax.fill_between(t, model(t, 3.0), model(t, 5.0), color=c_model, alpha=0.25, lw=0)
    ax.plot(t, model(t, 4.0), c=c_model, label=r'Model, $\tau = 4$ d')
    ax.plot(t, 0.5 * np.exp(-t / 4.0), c=c_env, ls='--', label=r'Envelope $e^{-t/\tau}/2$')
    ax.errorbar(t_obs, f_obs, yerr=f_err, fmt='o', c=c_data, label='Data')

    ax.set_xlabel(r'Time $t$ [days]')
    ax.set_ylabel(r'Flux $F_\nu$ [mJy]')
    ax.set_title(style)
    ax.set_xlim(0, 10)
    ax.legend(loc='upper right')

    fig.savefig(os.path.join(OUT, f'{style}.png'), dpi=200, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    for style, cycle, from_end in FIGURES:
        template_plot(style, cycle, from_end)
        print(f'{style}.png ({cycle})')
