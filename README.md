# A Game Server Architecture for the Development and Evaluation of Turn-Based Two Player Strategy Games

## Basic Game Server and Client README

## Overview

This repository contains code for a simple game server and client implemented in Python. The server allows two clients to connect and play, communicating over a network using JSON for data exchange.

## Components

1. **Server**: Handles client connections, game logic, and communication between clients.
2. **Client**: Connects to the server, sends player input, and receives game updates from the server. This is an example.
3. **Network**: Intermediary between server and client.
4. **Gat**: Implements the rules and mechanics of the game.

## Requirements

- Python 3.x
- Pygame
- Numpy
- Json
- Time
- Spicy

## Usage

1. **Server**: Run the server script (`server.py`) to start the game server. Make sure to specify the appropriate host and port. The server should be localhost, if you want to run it in your own network.

   ```bash
   python server.py
   ```

2. **Client**: Run the client script (`client.py`) to connect to the server and play the game. Input is right now the input in the terminal. You will need to start two clients in different terminals to start the game.

   ```bash
   python client.py
   ```

## Configuration

- Server: Modify the server script to change the host address and port as needed.
- Network: Adjust the networkt script to specify the server's address and port.

## Good to know

- You should be able to connect to the server with clients in various languages. Try and adapt. If your experiencing issues feel free to ask for help. I will try
- Red starts and is on top of the board
- The server sends the game state to the client in the following JSON format:

```python
output = {
    "board": "r1r11RG1r1r1/2r11r12/3r13/7/3b13/2b11b12/b1b11BG1b1b1 r",
    "turn": "r,
    "bothConnected": True,
    "time": 120000,
    "end": False
}
```

- You should answer in the following format. Where `"A7-B7-1"` represents a move from position A7 to position B7 with one soldier. if the guard is moved, it counts as 1 piece.

```json
{
    "move": "A7-B7-1"
}
```

- The game will be counted as a loss for a client who sends a unvalid or incorrectly parsed move.
- The game will be counted as a loss for a client who sends a move, if it is not their turn.

## Contest Server

If you want to start the game server with better logs, you need to call it with the logfile name. This is most conveinient with the contest script. Simply copy the path to your AI into the Template and declare which AIs should play against each other. Running the contest script results in the server and AIs starting automatically.

## Alpha Beta

Please note your configurations for the parameter of the evaluation function in configAlphaBeta.json and the expected moves per game in configTime.json.

## Genetic Algorithm

This framework contains an class for genetic learning. To controll it please state your parameters in evolution_config.json. You will also be asked for bounds for the different parameters. If not sure be generous.
To start the process simply run the evolutionary.py

## Different AI level

This framework contains three diffrent levels of AI opponents. To match with them, simply connect their clients to the server.

## Contest Tools

You can find a swiss bracket tool under swiss.py. Just add all players and their points (start with 0) to player.txt. It will automatically generate a match file.
You can also summarize game logs with summarize_games.py. It needs to get the path to the folder with the logs as start argument. It is currently oriented on the "Guard and Towers" logs.

## Change games

To change the game, that is currently under focus change the import in alphaBeta.py, evaluation.py, evolution.py, server.py, server_contest.py and if needed playManual.py. You don't need to change anythings else as long as the game is not a piece placement game.
You may use templateGame.py to implement new games to match the interfaces.

## Unit Tests

Unit Tests are currently deployed for "Guard and Towers". Change accordingly.

## Troubleshooting

- If you encounter any issues with the server or client communication, check for errors in the console output and ensure that the network configuration is correct. Feel free to ask me under <sarah.lengfeld@campus.tu-berlin.de> or <lengfeld.sarah@gmail.com>

## Credits

- Developed by Sarah Lengfeld
