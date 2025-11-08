#!/usr/bin/env python3
"""
Utility script to set or reset driver passwords in drivers.json
Usage: python set_password.py <ambulance_no> <new_password>
Example: python set_password.py AMB-101 mypassword123
"""

import json
import sys
from werkzeug.security import generate_password_hash

def set_driver_password(ambulance_no, password):
    """Set or update a driver's password in drivers.json"""
    try:
        # Load existing drivers
        try:
            with open('drivers.json', 'r') as f:
                drivers = json.load(f)
        except FileNotFoundError:
            drivers = {}
        
        # Generate password hash
        password_hash = generate_password_hash(password)
        
        # Update or create driver entry
        if ambulance_no in drivers:
            drivers[ambulance_no]['password_hash'] = password_hash
            print(f"✓ Updated password for {ambulance_no} ({drivers[ambulance_no].get('name', 'Unknown')})")
        else:
            # Create new driver entry
            drivers[ambulance_no] = {
                'name': f'Driver {ambulance_no}',
                'password_hash': password_hash
            }
            print(f"✓ Created new driver entry for {ambulance_no}")
        
        # Save back to file
        with open('drivers.json', 'w') as f:
            json.dump(drivers, f, indent=2)
        
        print(f"✓ Password set successfully for {ambulance_no}")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python set_password.py <ambulance_no> <new_password>")
        print("Example: python set_password.py AMB-101 mypassword123")
        sys.exit(1)
    
    ambulance_no = sys.argv[1]
    password = sys.argv[2]
    
    if len(password) < 4:
        print("✗ Error: Password must be at least 4 characters long")
        sys.exit(1)
    
    success = set_driver_password(ambulance_no, password)
    sys.exit(0 if success else 1)

