# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""

# ---- STEP 1: INITIAL SETUP & IMPORTS ----
import datetime      # Provides the date and time for each block's timestamp
import hashlib       # Used for SHA-256 hashing to secure the blocks
import json          # Used to format block data into a consistent string for hashing
import random        # Used in Proof of Stake to select a validator based on probability
from flask import Flask, jsonify, request   # Flask creates the web API; jsonify returns JSON; request reads input
from flask_cors import CORS                 # Allows the frontend (React/Next.js) to communicate with this Python API

# ---- STEP 2: THE BLOCKCHAIN CLASS (PROOF OF WORK LOGIC) ----
# This class contains the logic for a traditional mining-based blockchain.
class Blockchain:
    def __init__(self):
        # The chain starts as an empty list that will hold our blocks
        self.chain = []                          
        # Create the very first block (Genesis Block) manually
        self.create_block(proof=1, previous_hash='0')  
                          
    def create_block(self, proof, previous_hash):
        # A block is just a dictionary containing key pieces of information
        block = {
            'index': len(self.chain) + 1,        # The unique ID or number of the block
            'timestamp': str(datetime.datetime.now()),  # When the block was created
            'proof': proof,                      # The mathematical answer (nonce) from mining
            'previous_hash': previous_hash       # The secure link to the previous block
        }
        self.chain.append(block)                 # Save the block to our chain
        return block
    
    def get_previous_block(self):
        # Returns the last block currently in the list
        return self.chain[-1]   
    
    def proof_of_work(self, previous_proof):
        # The 'Mining' process: finding a number that solves a mathematical puzzle
        new_proof = 1            # Start guessing numbers at 1
        check_proof = False
        while check_proof is False:
            # We create a mathematical expression and hash it
            # The puzzle: find a number such that its squared difference from the last proof starts with '00000'
            hash_value = hashlib.sha256(str(new_proof**2 - previous_proof**2).encode()).hexdigest()
            if hash_value[:5] == '00000':   # If it starts with 5 zeros, the puzzle is solved!
                check_proof = True           
            else:
                new_proof += 1              # If not, increment and try again (this is the "work")
        return new_proof                    
    
    def hash(self, block):
        # Converts a block dictionary into a SHA-256 fingerprint (hash)
        # sort_keys=True ensures that the order of data doesn't change, which would change the hash
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()  
    
# ---- STEP 3: INITIALIZE THE WEB SERVER ----
app = Flask(__name__)   # Initialize the Flask application
CORS(app)               # Enable CORS so the browser doesn't block frontend requests

# Create a single instance of our Blockchain class
blockchain = Blockchain()   

# ---- STEP 4: PROOF OF STAKE (PoS) SIMULATION DATA ----
# In PoS, there is no mining. Instead, we use "Validators" and "Stakes".
validators = {}    # Stores validator names and their token amounts: {"Alice": 100}

# Define the starting block for the PoS chain
genesis_block = {
    "index": 0, 
    "data": "Genesis Block", 
    "validator": "System", 
    "hash": "0000...genesis"
}
pos_chain = [genesis_block] # Start the PoS chain with the genesis block

# ---- STEP 5: PROOF OF STAKE API ROUTES ----

@app.route('/add_validator', methods=['POST'])
def add_validator():
    # Allows users to register as a validator by "staking" tokens
    data = request.get_json()       # Get data from the frontend
    name = data.get('name')         
    stake = data.get('stake', 0)    
    
    if not name:
        return jsonify({'error': 'Validator name required'}), 400
    if stake < 10:
        return jsonify({'error': 'Minimum stake is 10 tokens to ensure skin in the game'}), 400
    
    validators[name] = stake        # Add or update the validator's stake
    return jsonify({'message': f'{name} successfully added/updated', 'validators': validators}), 200

@app.route('/get_validators', methods=['GET'])
def get_validators():
    # Returns the list of all people staking tokens
    return jsonify({'validators': validators})

@app.route('/pos_create_block', methods=['POST'])
def pos_create_block():
    # The process of choosing a validator to "forge" the next block
    if not validators:
        return jsonify({'error': 'No validators registered. Please add a validator first.'}), 400
    
    data = request.get_json()
    tx_data = data.get('data', 'Initial Data')
    
    # --- WEIGHTED SELECTION LOGIC ---
    # People with more "Stake" have a higher chance of being picked.
    total_stake = sum(validators.values())          
    pick = random.uniform(0, total_stake)           # Pick a random number between 0 and total tokens
    current_acc = 0
    for validator, stake in validators.items():
        current_acc += stake                        
        if current_acc >= pick:
            chosen_validator = validator             # The "winner" who gets to create the block
            break
    
    # Create the new PoS block
    new_block = {
        "index": len(pos_chain),
        "data": tx_data,
        "validator": chosen_validator,                  
        "stake": validators[chosen_validator],          
        "timestamp": str(datetime.datetime.now()),
        "hash": hashlib.sha256(f"{len(pos_chain)}{tx_data}{chosen_validator}".encode()).hexdigest()
    }
    pos_chain.append(new_block)
    return jsonify({'block': new_block, 'chain_length': len(pos_chain)}), 200

@app.route('/get_pos_chain', methods=['GET'])
def get_pos_chain():
    # Returns the entire Proof of Stake history
    return jsonify({'chain': pos_chain, 'length': len(pos_chain)}), 200

@app.route('/reset_pos', methods=['POST'])
def reset_pos():
    # Clears the validators and restores the PoS chain to just the Genesis Block
    global validators, pos_chain    
    validators = {}                 
    pos_chain = [genesis_block]     
    return jsonify({'message': 'PoS simulation has been reset'}), 200

# ---- STEP 6: PROOF OF WORK API ROUTES ----

@app.route('/mine_block', methods=['GET']) 
def mine_block():
    # Triggers the 'Proof of Work' (Mining) logic
    previous_block = blockchain.get_previous_block() # 1. Find the last block
    previous_proof = previous_block['proof']         # 2. Get its proof
    proof = blockchain.proof_of_work(previous_proof) # 3. Solve the puzzle for the new block
    previous_hash = blockchain.hash(previous_block)  # 4. Get the fingerprint of the last block
    block = blockchain.create_block(proof, previous_hash) # 5. Create and add the new block
    
    response = {
        'message': 'Congratulations, you successfully mined a block!',
        'index': block['index'],
        'time_stamp': block['timestamp'],
        'previous_hash': block['previous_hash'],
        'proof': block['proof']
    }
    return jsonify(response), 200

@app.route('/get_chain', methods=['GET']) 
def get_chain():
    # Returns the entire Proof of Work history
    response = {
        'chain': blockchain.chain,
        'length': len(blockchain.chain)
    }
    return jsonify(response), 200
    
# ---- STEP 7: START THE APPLICATION ----
if __name__ == '__main__':
    # Start the server on port 5000
    app.run(host='0.0.0.0', port=5000)









