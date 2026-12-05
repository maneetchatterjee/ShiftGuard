FROM python:3.12-slim-bookworm
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libegl1 libgl1 libopengl0 libglib2.0-0 git && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir '.[test,robot]' scikit-learn==1.7.2
COPY vendor ./vendor
COPY configs ./configs
COPY tests ./tests
COPY scripts ./scripts
ENV MUJOCO_GL=egl PYOPENGL_PLATFORM=egl PYTHONPATH=/app/src
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
