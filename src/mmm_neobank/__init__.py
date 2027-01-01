"""Shared code of the neobank MMM. Start with docs/guia.md.

datos.py    which columns the model uses and how to load them
modelo.py   model specification (DEC-012), fitting and diagnostics
metricas.py prediction error and contribution per channel
experimento.py effect of a Brand experiment, with the regression of notebook 04
verdad.py   true curves from the generator. Do not import it before fitting a model.
"""
