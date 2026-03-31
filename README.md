# Missing Media Scanner

A Python application that scans your TV shows and movies library to identify missing episodes and movies in series/collections.

## Features

- **TV Show Scanning**: Automatically detects missing episodes in TV series
- **Movie Collection Scanning**: Identifies missing movies in franchises/collections
- **Smart Parsing**: Uses guessit library to intelligently parse media filenames
- **TMDB Integration**: Validates against The Movie Database for accurate metadata
- **Detailed Reports**: Generates comprehensive reports of missing content

## Prerequisites

- Python 3.8 or higher
- TMDB API key (free from https://www.themoviedb.org/settings/api)

## Installation

1. Clone or download this repository
2. Create a virtual environment:
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: ```venv\Scripts\activate```
   - Linux/Mac: ```source venv/bin/activate```

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and configure:
   ```
   cp .env.example .env
   ```

6. Edit `.env` and add your TMDB API key and media paths

## Usage

Run the scanner:
```
python -m src.main
```

## Configuration

Edit the `.env` file to configure:
- `TMDB_API_KEY`: Your TMDB API key
- `TV_SHOWS_PATH`: Path to your TV shows directory
- `MOVIES_PATH`: Path to your movies directory
- `REPORT_FORMAT`: Output format (console, json, csv)

## Project Structure

- `src/scanner.py`: Directory scanning and file discovery
- `src/parser.py`: Filename parsing and metadata extraction
- `src/api_client.py`: TMDB API integration
- `src/reporter.py`: Report generation
- `src/config.py`: Configuration management
- `src/main.py`: Main application entry point

## License

MIT License
