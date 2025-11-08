import ipfshttpclient

def connect_ipfs():
    
    #Connects to local IPFS node running at localhost:5001.
    #Make sure IPFS daemon is running before using this.
    
    try:
        client = ipfshttpclient.connect("/ip4/127.0.0.1/tcp/5001")
        print("✅ Connected to IPFS successfully!")
        return client
    except Exception as e:
        print("❌ Failed to connect to IPFS:", e)
        return None

def upload_to_ipfs(filepath):
   
    #Uploads a given file (like your JSON certificate) to IPFS.
    #Returns the IPFS hash (CID).
   
    client = connect_ipfs()
    if not client:
        return None
    
    try:
        res = client.add(filepath)
        ipfs_hash = res["Hash"]
        print(f"📦 File '{filepath}' uploaded to IPFS with hash: {ipfs_hash}")
        return ipfs_hash
    except Exception as e:
        print("❌ IPFS upload failed:", e)
        return None

def get_file_from_ipfs(ipfs_hash):
  
    #Retrieves file content from IPFS using its hash.
    
    client = connect_ipfs()
    if not client:
        return None

    try:
        data = client.cat(ipfs_hash)
        print(f"📥 File retrieved from IPFS hash: {ipfs_hash}")
        return data.decode("utf-8")
    except Exception as e:
        print("❌ Failed to fetch from IPFS:", e)
        return None
