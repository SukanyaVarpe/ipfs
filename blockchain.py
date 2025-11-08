# blockchain.py
import json
import os
import hashlib
import time

class Block:
    def __init__(self, index, timestamp, data, previous_hash, hash=None):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = hash or self.calculate_hash()

    def calculate_hash(self):
        # converts data into string
        # Cryptographic hash functions (like sha256) don’t understand Python objects (like integers, dicts, lists, etc.).
        # They can only work on binary data (bytes).
        # before hashing, we must turn our entire block’s content into a single byte sequence
        block_string = f"{self.index}{self.timestamp}{self.data}{self.previous_hash}"
        # Encode the string to bytes (required by hashlib)
        encoded_block = block_string.encode()
        # Generate SHA-256 hash of the encoded block
        hash_object = hashlib.sha256(encoded_block)
        # Convert the hash object into a readable hexadecimal string
        hash_hex = hash_object.hexdigest()
        # Return the final hash value
        return hash_hex

    # Python objects (like Block) can’t easily be saved as JSON or displayed in a readable way.
    # So we convert them into a dictionary, which can easily be:
    # Saved into a .json file
    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

class Blockchain:
    def __init__(self):
        self.chain = []
        self.file_path = "data/blockchain.json"
        # Loads existing blockchain, preserves previous state.
        self.load_chain()

    def create_genesis_block(self):
        # The first block of the chain, called the “Genesis Block”
        genesis_block = Block(0, time.time(), "Genesis Block", "0")
        # This adds the genesis block into your blockchain’s list
        self.chain.append(genesis_block)
        self.save_chain()

    def get_last_block(self):
        # self.chain[-1] gives you the last block added to the chain — which is the most recent block.
        return self.chain[-1]

    def add_block(self, data):
        last_block = self.get_last_block()
        new_block = Block(len(self.chain), time.time(), data, last_block.hash)
        self.chain.append(new_block)
        self.save_chain()

    def is_chain_valid(self):
        # Checks integrity of entire blockchain
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Recalculate and verify if stored hash matches new calculated hash
            if current.hash != current.calculate_hash():
                return False
            # Ensure each block points correctly to its predecessor
            if current.previous_hash != previous.hash:
                return False
        return True

    def save_chain(self):
        os.makedirs("data", exist_ok=True)
        with open(self.file_path, "w") as f:
            # It goes through every block (b) in your blockchain and converts it into a dictionary using its to_dict() method.
            json.dump([b.to_dict() for b in self.chain], f, indent=4)

    def load_chain(self):
        # Loads blockchain data if already present, else creates genesis block
        if not os.path.exists(self.file_path):
            self.create_genesis_block()
            return
        with open(self.file_path, "r") as f:
            blocks = json.load(f)
            # This line recreates the Block objects from that list of dictionaries.
            self.chain = [Block(**block) for block in blocks]

    # This function simply returns the blockchain in a format that can be easily printed or sent as JSON.
    def get_chain(self):
        return [block.to_dict() for block in self.chain]
