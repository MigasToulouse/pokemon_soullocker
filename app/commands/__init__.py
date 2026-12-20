"""One module per command, each with run(). Commands look after the program itself and never touch the run:
that is what modes/ is for. cli.main checks the packages they need before importing them."""
