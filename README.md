# Advanced Hotel Finder Agent

[Live project website](https://tirth1263.github.io/hotel-finder-agent/) | [GitHub repository](https://github.com/tirth1263/hotel-finder-agent)

Advanced Hotel Finder Agent is a Streamlit application that helps travelers discover hotels and stays with natural language search, structured filters, listing detail retrieval, and AI-generated recommendations. It combines a clean Streamlit interface with Nebius-hosted models and Model Context Protocol (MCP) tooling for property search.

The app is designed as a practical travel research assistant: describe where you want to go, tune dates and guest details, add budget and amenity preferences, then export the AI response with the original search parameters for later comparison.

## Highlights

- AI-powered hotel search using Nebius model access.
- MCP integration with the OpenBNB Airbnb MCP server through `npx @openbnb/mcp-server-airbnb`.
- Quick, advanced, and listing detail search modes.
- Date, guest, pet, room type, star rating, price, and amenity filters.
- Session search history with JSON export.
- User-friendly validation for locations, dates, guests, and price ranges.
- Deployment-ready Streamlit configuration, Dockerfile, Render blueprint, and GitHub Pages project site.

## Features

### Smart Search Capabilities

- Natural-language queries for flexible travel planning.
- Multiple search modes for quick discovery, filtered comparison, and specific hotel details.
- Location support for cities, states, regions, and neighborhoods.
- Date-based filtering with check-in and check-out validation.
- Guest configuration for adults, children, infants, and pets.

### Advanced Filtering

- Nightly price range controls.
- Room type preferences such as single rooms, double rooms, suites, family rooms, and executive rooms.
- Minimum star rating preferences.
- Amenity multi-select for WiFi, pool, gym, spa, parking, shuttle, room service, business center, and more.
- Custom preference field for special requirements such as quiet rooms, transit access, or flexible cancellation.

### Results and Data Management

- Markdown-formatted recommendation reports.
- Price, rating, location, amenity, and booking-link guidance when available from the MCP response.
- Search history stored in Streamlit session state.
- JSON export with query, mode, parameters, timestamp, and AI result.
- Clear error messages for missing API keys, invalid dates, connection issues, and timeouts.

## Installation

### Prerequisites

- Python 3.11 or higher.
- Node.js 20 or higher for `npx` and the MCP server.
- Nebius API key for AI model access.

### Setup Instructions

1. Clone the repository:

   ```bash
   git clone https://github.com/tirth1263/hotel-finder-agent.git
   cd hotel-finder-agent
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   If you use `uv`, this project also supports:

   ```bash
   uv sync
   ```

3. Set up environment variables:

   ```bash
   cp .env.example .env
   ```

   Add your Nebius key:

   ```bash
   NEBIUS_API_KEY=your_nebius_api_key_here
   ```

4. Run the application:

   ```bash
   streamlit run main.py
   ```

## Configuration

### Required Secret

| Variable | Purpose |
| --- | --- |
| `NEBIUS_API_KEY` | Enables Nebius model access for live AI-powered hotel search. |

### Optional Settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `DEFAULT_MODEL` | `deepseek-ai/DeepSeek-V3-0324` | Default model shown in the sidebar. |
| `DEFAULT_TEMPERATURE` | `0.3` | Default response creativity. |
| `AIRBNB_MCP_IGNORE_ROBOTS_TXT` | `true` | Default value for the robots.txt bypass toggle. |

## Usage Guide

### Quick Search

1. Open the `Quick Search` tab.
2. Enter a destination.
3. Choose a search type such as best deals, luxury hotels, family stays, or business travel.
4. Review or edit the generated natural-language query.
5. Run the search.

### Advanced Search

1. Open the `Advanced Search` tab.
2. Fill in destination, dates, guests, pets, budget, room type, rating, and amenities.
3. Add any custom preferences.
4. Review the generated query.
5. Execute the advanced search and export the result if useful.

### Listing Details

1. Open the `Listing Details` tab.
2. Enter a hotel name, listing ID, or exact property title.
3. Add a location for better disambiguation.
4. Run the details query to retrieve a property-focused report.

## Architecture

```mermaid
flowchart LR
    A["Streamlit UI"] --> B["Validation and query builders"]
    B --> C["Hotel agent runner"]
    C --> D["Nebius model via Agno"]
    C --> E["MCP client session"]
    E --> F["OpenBNB Airbnb MCP server"]
    F --> G["Property search and listing details"]
    D --> H["Markdown recommendation report"]
    H --> I["Streamlit results, history, JSON export"]
```

### Core Components

- `main.py`: Streamlit interface, forms, session state, progress indicators, and export controls.
- `hotel_finder/query_builder.py`: Turns structured form inputs into clear natural-language search queries.
- `hotel_finder/validation.py`: Validates locations, dates, guest counts, listing identifiers, and price ranges.
- `hotel_finder/agent.py`: Starts the MCP server, creates the Agno/Nebius agent, applies timeout handling, and returns formatted results.
- `docs/`: Public GitHub Pages project website.

## Project Structure

```text
hotel-finder-agent/
|-- main.py                    # Main Streamlit application
|-- pyproject.toml             # Project metadata and dependencies
|-- requirements.txt           # Streamlit Cloud friendly dependency list
|-- Dockerfile                 # Container deployment
|-- render.yaml                # Render blueprint
|-- README.md                  # Project documentation
|-- .env.example               # Environment variables template
|-- .streamlit/
|   `-- config.toml            # Streamlit theme and server settings
|-- hotel_finder/
|   |-- agent.py               # Nebius + MCP agent runner
|   |-- query_builder.py       # Query construction helpers
|   `-- validation.py          # Input validation helpers
|-- assets/                    # Static app assets
|-- docs/                      # Published GitHub Pages website
`-- tests/                     # Unit tests
```

## Deployment

### Published Project Website

The project website is published with GitHub Pages:

```text
https://tirth1263.github.io/hotel-finder-agent/
```

### Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a new Streamlit app from `tirth1263/hotel-finder-agent`.
3. Set the entry file to `main.py`.
4. Add `NEBIUS_API_KEY` in app secrets.
5. Make sure the deployment environment supports Node.js because the MCP server runs through `npx`.

### Docker

```bash
docker build -t hotel-finder-agent .
docker run -p 8501:8501 -e NEBIUS_API_KEY=your_key hotel-finder-agent
```

### Render

The repository includes `render.yaml`. Create a new Render Blueprint from this repo and add `NEBIUS_API_KEY` as a secret environment variable.

## Troubleshooting

### Authentication Errors

- Confirm `NEBIUS_API_KEY` is set in `.env`, Streamlit secrets, or deployment environment variables.
- Check Nebius key permissions, quotas, and model access.

### MCP or Connection Issues

- Confirm Node.js and `npx` are installed locally.
- Try the Dockerfile if your host environment does not have Node.js.
- Increase the request timeout in the sidebar.
- Use a more specific destination if broad searches time out.

### Search Quality Issues

- Add dates, guest counts, and budget to narrow the result set.
- Use neighborhood names when searching large cities.
- Add custom preferences such as transit access, parking, or family-friendly amenities.

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run tests:

```bash
pytest
```

Format code:

```bash
black .
isort .
```

## Contributing

Contributions are welcome. A good pull request should:

1. Keep the Streamlit workflow simple and user-friendly.
2. Add or update tests for validation, query building, or agent behavior.
3. Keep secrets out of commits.
4. Update this README when behavior, setup, or deployment changes.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- Streamlit for the interactive app framework.
- Model Context Protocol for standardizing external tool access.
- Nebius for model inference.
- OpenBNB Airbnb MCP server for property search tooling.
- The open-source AI app community for inspiration around MCP-powered agent workflows.

