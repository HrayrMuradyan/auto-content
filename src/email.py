import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

sender_email = "hrayrmuradyan1000@gmail.com"
receiver_email = "poweryourmotive@gmail.com"
password = "azcmmgbfvbmrivei"

def send_email(sender_email, receiver_email, password, video_metadata, subject="Your Shorts is Uploaded to YouTube!"):
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    body = f"""\
    <html>
    <body>
    <p>Hello, this email is to inform you that your video has been uploaded to YouTube.</p>

    <p><b>These are the characteristics of the video:</b></p>

    <ul>
        <li><b>Video ID:</b> {video_metadata["video_id"]}</li>
        <li><b>Title:</b> {video_metadata["title"]}</li>
        <li><b>Description:</b> {video_metadata["description"]}</li>
        <li><b>Status:</b> {video_metadata["status"]["privacyStatus"]}</li>
        <li><b>Video file:</b> {video_metadata["video_file"]}</li>
    </ul>

    <p><b>Parameters:</b></p>
    <ul>
        <li><b>Music:</b> {video_metadata["parameters"]["music_path"]}</li>
        <li><b>Main Text:</b> {video_metadata["parameters"]["main_text"]}</li>
        <li><b>Rectangle color:</b> {video_metadata["parameters"]["rect_color"]}</li>
        <li><b>Final Duration:</b> {video_metadata["parameters"]["final_duration"]}</li>
        <li><b>Main text appear function:</b> {video_metadata["parameters"]["main_text_appear_func"]}</li>
    </ul>

    <p><b>→ Link:</b> <a href="https://www.youtube.com/shorts/{video_metadata["video_id"]}">Watch on YouTube</a></p>

    <p>Best,<br>AutoContent</p>
    </body>
    </html>
    """

    message.attach(MIMEText(body, "html"))

    # Connect to the SMTP server and send email
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)  # Gmail SMTP server
        server.starttls()  # Secure the connection
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message.as_string())
        response = "Email sent successfully!"
    except Exception as e:
        response = f"Error sending an email: {e}"
    finally:
        server.quit()
        return response
    