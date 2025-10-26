import requests
import os
import time
import base64
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = "galvanic-smoke-476208-t3"
LOCATION_ID = "us-central1"
API_ENDPOINT = "us-central1-aiplatform.googleapis.com"
MODEL_ID = "veo-3.1-fast-generate-preview"

VIDEO_PARAMS = {
    "aspectRatio": "9:16",
    "sampleCount": 1,
    "durationSeconds": "8",
    "personGeneration": "allow_all",
    "addWatermark": True,
    "includeRaiReason": True,
    "generateAudio": True,
    "resolution": "720p",
}


def make_api_request(prompt="ENTER PROMPT HERE"):
    print(f"Making API request with prompt: {prompt}")
    try:
        access_token = os.environ.get("GOOGLE_ACCESS_TOKEN")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}",
        }

        request_data = {
            "endpoint": f"projects/{PROJECT_ID}/locations/{LOCATION_ID}/publishers/google/models/{MODEL_ID}",
            "instances": [{"prompt": prompt}],
            "parameters": VIDEO_PARAMS,
        }

        url = f"https://{API_ENDPOINT}/v1/projects/{PROJECT_ID}/locations/{LOCATION_ID}/publishers/google/models/{MODEL_ID}:predictLongRunning"
        response = requests.post(url, headers=headers, json=request_data)
        response.raise_for_status()
        return response.json()["name"]
    except Exception as e:
        print(f"Error making API request: {e}")
        return None


def check_operation_status(operation_id, max_wait_time=300, poll_interval=10):
    access_token = os.environ.get("GOOGLE_ACCESS_TOKEN")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }

    fetch_data = {"operationName": operation_id}
    url = f"https://{API_ENDPOINT}/v1/projects/{PROJECT_ID}/locations/{LOCATION_ID}/publishers/google/models/{MODEL_ID}:fetchPredictOperation"

    start_time = time.time()
    print(f"Checking operation status for: {operation_id}")

    while time.time() - start_time < max_wait_time:
        response = requests.post(url, headers=headers, json=fetch_data)
        response.raise_for_status()
        response_data = response.json()

        if response_data.get("done"):
            print("Operation completed!")
            return response_data

        elapsed_time = int(time.time() - start_time)
        print(f"Operation still running... (elapsed: {elapsed_time}s)")
        time.sleep(poll_interval)

    print(f"Operation check timed out after {max_wait_time} seconds")
    return None


# def main():
#     # prompt = "A beautiful sunset over mountains with birds flying"
#     prompt = "An orangutan learning to play the piano. Soft notes, then a sudden flawless melody fills the room."
#     print("Starting Veo video generation request...")

#     operation_id = make_api_request(prompt)
#     print(f"Success! Operation ID: {operation_id}")
#     print("Checking operation status...")

#     operation = check_operation_status(operation_id)
#     if operation and operation.get("done"):
#         print("Video generation completed successfully!")

#         # Get the base64 encoded video data
#         video_data_b64 = operation["response"]["videos"][0]["bytesBase64Encoded"]

#         # Decode the base64 data
#         video_data = base64.b64decode(video_data_b64)

#         # Save as binary video file
#         with open(
#             f"videos/generated_video_{time.time()}.mp4",
#             "wb",
#         ) as f:
#             f.write(video_data)

#         print("Video saved as videos folder")
#     else:
#         print("Operation failed or timed out")


# if __name__ == "__main__":
#     main()
