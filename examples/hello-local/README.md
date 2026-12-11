# Saluti — release `hello-local`

Realizzazione del programma UC [Saluti](../hello/uc.md) per il profilo
[Personale, locale](../hello/profiles/personal-local.profile.uc.md).

## Avvio

Serve Python 3.8 o successivo, nient'altro.

```
python app.py
```

Si apre il browser sulla schermata Benvenuto; Ctrl+C nel terminale per chiudere. Il
programma risponde solo dal computer locale.

## Prova

```
python -m unittest discover -s tests -v
```

`tests/test_examples.py` contiene gli esempi del programma, `tests/test_other.py` le altre
prove. La cartella `.uc/` registra da che cosa è nata la release (vedi `.uc/release.md`).
