import sys
from pathlib import Path
from src.logger import logger
import requests
from tqdm import tqdm
import bz2

HETIONET_URL = "https://github.com/hetio/hetionet/raw/main/hetnet/json/hetionet-v1.0.json.bz2"


def download_file(
        url: str,
        output_path: Path,
        decompress_bz2: bool = True
    ) -> bool:
        """
        Download a file from URL with progress bar.

        Parameters
        ----------
        url : str
            URL to download from
        output_path : Path
            Path to save the file
        decompress_bz2 : bool
            If True and file is .bz2, decompress it

        Returns
        -------
        bool
            True if successful, False otherwise
        """
        try:
            logger.info(f"Downloading from {url}")

            response = requests.get(url, stream=True)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))

            temp_path = output_path.with_suffix(output_path.suffix + '.bz2') if decompress_bz2 and not url.endswith('.bz2') else output_path
            if url.endswith('.bz2') and decompress_bz2:
                temp_path = output_path.with_suffix(output_path.suffix + '.bz2')

            with open(temp_path, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=output_path.name) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))

        
            if decompress_bz2 and str(temp_path).endswith('.bz2'):
                logger.info(f"Decompressing {temp_path.name}")

                with bz2.open(temp_path, 'rb') as f_in:
                    with open(output_path, 'wb') as f_out:
                        while True:
                            chunk = f_in.read(8192)
                            if not chunk:
                                break
                            f_out.write(chunk)

                
                temp_path.unlink()
                logger.info(f"Decompressed to {output_path}")

            logger.info(f"Successfully downloaded to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to download {url}: {e}")
            return False
        


def download_hetionet_data(
        output_path: Path = Path("data/hetionet-v1.0.json"),
        decompress_bz2: bool = True
    ) -> bool:
        """
        Download Hetionet data.

        Parameters
        ----------
        output_path : Path
            Path to save the Hetionet data
        decompress_bz2 : bool
            If True, decompress the .bz2 file

        Returns
        -------
        bool
            True if successful, False otherwise
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        return download_file(
            url=HETIONET_URL,
            output_path=output_path,
            decompress_bz2=decompress_bz2
        )

if __name__ == "__main__":
    download_hetionet_data()


