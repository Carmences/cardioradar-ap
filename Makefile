.PHONY: instalar test demo app validar docs datos

instalar:        ## instala el paquete con la app y las pruebas
	pip install -e ".[dev]"

test:            ## pruebas automáticas
	python -m pytest -q

demo:            ## tres casos de referencia por consola
	python -m cardioradar demo

app:             ## bandeja en el navegador
	streamlit run app/streamlit_app.py

validar:         ## protocolo de validación completo -> docs/VALIDACION.md
	python -m cardioradar validar

docs:            ## regenera la documentación clínica desde config/
	python -m cardioradar docs

datos:           ## descarga los conjuntos públicos usados en la validación
	bash scripts/descargar_datos.sh
