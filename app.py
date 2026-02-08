from flask import Flask, render_template, request, jsonify
from flask_mail import Mail, Message
from dotenv import load_dotenv
import os
import json
from datetime import datetime

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Flask-Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_USERNAME')

mail = Mail(app)

# Route for homepage
@app.route('/')
def index():
    return render_template('index.html')

# Route for contact form submission
@app.route('/contact', methods=['POST'])
def contact():
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')
        
        # Validate inputs
        if not name or not email or not message:
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        # Save to JSON file (simple database alternative)
        save_message_to_file(name, email, message)
        
        # Send email notification (optional - requires email setup)
        try:
            send_email_notification(name, email, message)
        except Exception as e:
            print(f"Email sending failed: {e}")
            # Continue even if email fails
        
        return jsonify({'success': True, 'message': 'Message sent successfully!'}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

def save_message_to_file(name, email, message):
    """Save contact messages to a JSON file"""
    message_data = {
        'name': name,
        'email': email,
        'message': message,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Create messages file if it doesn't exist
    if not os.path.exists('messages.json'):
        with open('messages.json', 'w') as f:
            json.dump([], f)
    
    # Read existing messages
    with open('messages.json', 'r') as f:
        messages = json.load(f)
    
    # Add new message
    messages.append(message_data)
    
    # Write back to file
    with open('messages.json', 'w') as f:
        json.dump(messages, f, indent=4)

def send_email_notification(name, email, message):
    """Send email notification when contact form is submitted"""
    msg = Message(
        subject=f'Portfolio Contact: Message from {name}',
        recipients=[os.getenv('MAIL_USERNAME')],
        body=f"""
        New message from your portfolio website:
        
        Name: {name}
        Email: {email}
        
        Message:
        {message}
        
        ---
        Sent from your portfolio contact form
        """
    )
    mail.send(msg)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
## Step 6: Create `.env` file (Email Configuration)

