.PHONY: setup train evaluate predict test
setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
train:
	python scripts/train.py --config configs/base.yaml
evaluate:
	python scripts/evaluate.py --config configs/base.yaml
predict:
	python scripts/predict.py --config configs/base.yaml
test:
	python -m pytest -q
