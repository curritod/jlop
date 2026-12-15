# JLoP

<p align="center">
<img src="logo/jlop_logo_final.png" alt="GraviPy Logo" width="60%">
</p>

**J**ust **LO**vely  **P**lots is a Python package that offers a a quick and easy way of making publication quality plots.

## Instalation

The package can be installed directly from pip

```bash
pip install jlop
```

## Usage

To use the packagage, just import it and load your desired style.

```python
import jlop
jlop.set_style('modern')
```

The current avaliable styles are

- `modern` (default)
- `classic`: LaTeX-rendered Computer Modern text and math
- `prd`: LaTeX-rendered Times text and math (`newtx`), as in Physical Review Letters, Physical Review D and other APS journals
- `retro`: SuperMongo-era astrophysics plots, with the Hershey Complex Roman font
- `idl`: like `retro`, with the Hershey Simplex Roman font of IDL and PGPLOT
- `futuristic`
- `handwritten`

Each style comes with its own color cycle, which can be changed with

```python
jlop.set_colorcycle('gravipy')
```

## Examples

The same plot in a few styles and color cycles (made with [`examples/readme_examples.py`](examples/readme_examples.py)):

| `modern` + `gravipy` |
|:---:|
| ![modern](examples/figures/modern.png) |
| **`classic` + `sunset`** |
| ![classic](examples/figures/classic.png) |
| **`idl` + `gravipy_pastel`** |
| ![idl](examples/figures/idl.png) |

## Known Issues

In some machines, for the Latex rendering to work, the following packages might need to be installed:

- `texlive` 
- `texlive-latex-extra` 
- `dvipng`
- `cm-super`
- `texlive-fonts-extra` (provides `newtx`, used by the `prd` style)
