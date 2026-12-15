.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara670 demo

grafico:
	./bin/ara670 grafico assets/grafico.svg

serve:
	./bin/ara670 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara670 grafico /tmp/ara670-grafico-check.svg
	diff assets/grafico.svg /tmp/ara670-grafico-check.svg
	./bin/ara670 demo > /dev/null
	./bin/ara670 analisar exemplo/mencoes-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
