# Docker Lab 1: Training a Model in a Container

This lab packages a scikit-learn script that trains a Random Forest on the Iris dataset into a Docker image, then runs the training inside a container.

## How to Run

```bash
docker build -t lab1:v2 .

# Train: the model and metrics are saved to ./output on your machine
docker run --rm -v "$PWD/output:/app/output" lab1:v2

# Use the saved model in a new container
docker run --rm -v "$PWD/output:/app/output" lab1:v2 python predict.py

# Change settings without rebuilding
docker run --rm -e N_ESTIMATORS=5 -v "$PWD/output:/app/output" lab1:v2

# Save the image to a file (from the original lab)
docker save lab1:v2 > my_image.tar
```

## My Changes

I built and ran the original first ([proofs/01_baseline_original.txt](proofs/01_baseline_original.txt)). It worked, but had three problems: the model was saved **inside** the container and was gone once it stopped, the model was never evaluated, and the image was 2.06 GB.

1. **Keep the model after the container exits.** The script saves to an output folder (`OUTPUT_DIR`), and I mount it as a volume with `-v`. The model and a `metrics.json` file now show up in `./output` on my machine.
2. **Evaluate the model.** The script prints test accuracy and a classification report, and saves the accuracy to `metrics.json`.
3. **Reuse the model.** I added `predict.py`, which loads the saved model in a new container and predicts 3 flowers.
4. **Smaller, faster image.** I used `python:3.10-slim`, pinned the package versions, and copied `requirements.txt` before the code so `pip install` is cached. The image went from **2.06 GB to 555 MB**, and the `docker save` tar from **507 MB to 115 MB**.

I also made the number of trees configurable with `-e N_ESTIMATORS=...`, and added `.gitignore` / `.dockerignore` so the model files and `.tar` don't get committed or copied into the image.

## Proofs

| File | Shows |
|---|---|
| [01_baseline_original.txt](proofs/01_baseline_original.txt) | Original: model only inside the stopped container, 2.06 GB image, no accuracy |
| [02_docker_build.txt](proofs/02_docker_build.txt) | Build log of my image |
| [03_run_with_volume.txt](proofs/03_run_with_volume.txt) | Training (100% test accuracy), model files on the host, `predict.py`, and `N_ESTIMATORS=5` (96.7%) |
| [04_image_size.txt](proofs/04_image_size.txt) | Image and `.tar` sizes before/after, and a rebuild where every step is cached |

## Reflection

The main thing I learned is that a container's files disappear with it. The original lab printed "The model training was successful", but the model was stuck inside a stopped container, and a new container from the same image didn't have it. Using a volume connects a folder on my machine to the container, so the output survives. That's important for ML, where the trained model is the whole point.

I also learned that the base image matters a lot. Just switching from `python:3.10` to `python:3.10-slim` cut the image by about 75%, because the full image includes compilers and tools this script never uses. The order of steps in the Dockerfile matters too. Installing the requirements before copying the code means Docker reuses the cached install when I only change the code.

The model got 100% test accuracy, but I don't think that means much. The test set is only 30 flowers, and Iris is a very easy dataset. With only 5 trees it still got 96.7%. If I kept going, I'd use cross-validation for a more reliable score, and run the container as a non-root user.
