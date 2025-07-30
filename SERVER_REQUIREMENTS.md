# Server Requirements for Bilingual Transcriber Application

## Project Overview
**Bilingual Transcriber** is an AI-powered transcription and translation system that processes audio/video files and provides bilingual (English ↔ Urdu) transcription with advanced analytics, speaker diarization, and multiple export formats.

## Application Architecture
- **Backend**: Flask API (Python 3.8+)
- **Frontend**: React.js with Vite
- **AI Models**: OpenAI Whisper (transcription), PyTorch (speaker diarization)
- **Translation**: Google Translate API
- **File Processing**: FFmpeg, Audio processing libraries

---

## Minimum Server Specifications

### **Virtual Machine Requirements**

#### **CPU (Processor)**
- **Cores**: 4 CPU cores minimum, 8 cores recommended
- **Architecture**: x86_64 (64-bit)
- **Speed**: 2.5 GHz minimum, 3.0+ GHz recommended
- **Reasoning**: 
  - Whisper model inference is CPU-intensive
  - Audio preprocessing requires significant processing power
  - Speaker diarization with PyTorch models needs parallel processing

#### **RAM (Memory)**
- **Minimum**: 8 GB RAM
- **Recommended**: 16 GB RAM
- **Optimal**: 32 GB RAM for production workloads
- **Reasoning**:
  - Whisper medium model requires ~2-3 GB RAM
  - PyTorch speaker diarization models need 4-6 GB RAM
  - Audio processing buffers and temporary files
  - Multiple concurrent user support

#### **Storage**
- **Minimum**: 50 GB SSD
- **Recommended**: 100 GB SSD
- **Optimal**: 200+ GB SSD for production
- **Storage Type**: SSD (Solid State Drive) mandatory
- **Reasoning**:
  - AI model files: ~5-10 GB
  - Temporary audio processing files
  - User uploads and processed files
  - System logs and application data

#### **Network**
- **Bandwidth**: 100 Mbps minimum, 1 Gbps recommended
- **Latency**: Low latency connection for API responsiveness
- **Reasoning**:
  - File uploads (up to 500MB per file)
  - Model downloads during setup
  - Real-time progress updates

---

## Recommended Server Configuration

### **Development/Testing Environment**
```
CPU: 4 cores @ 2.5 GHz
RAM: 8 GB
Storage: 50 GB SSD
OS: Ubuntu 20.04 LTS or CentOS 8
Network: 100 Mbps
```

### **Production Environment**
```
CPU: 8 cores @ 3.0+ GHz
RAM: 16-32 GB
Storage: 200 GB SSD
OS: Ubuntu 22.04 LTS
Network: 1 Gbps
Load Balancer: Recommended for high availability
```

---

## Software Requirements

### **Operating System**
- **Primary**: Ubuntu 22.04 LTS (recommended)
- **Alternative**: Ubuntu 20.04 LTS, CentOS 8, RHEL 8
- **Architecture**: x86_64 (64-bit)

### **System Dependencies**
```bash
# Essential system packages
sudo apt update
sudo apt install -y python3.8+ python3-pip python3-venv
sudo apt install -y ffmpeg
sudo apt install -y git curl wget
sudo apt install -y build-essential
sudo apt install -y libsndfile1-dev
sudo apt install -y nginx (for production)
sudo apt install -y supervisor (for process management)
```

### **Python Environment**
- **Python Version**: 3.8 or higher (3.9+ recommended)
- **Virtual Environment**: Required for dependency isolation
- **Package Manager**: pip

### **Key Python Dependencies**
```
flask==2.3.3
flask-cors==4.0.0
openai-whisper==20231117
torch==2.1.0
torchaudio==2.1.0
pyannote.audio==3.1.1
numpy==1.24.3
soundfile==0.12.1
ffmpeg-python==0.2.0
googletrans==3.1.0a0
scikit-learn==1.3.0
matplotlib==3.7.2
pandas==2.0.3
```

---

## Performance Considerations

### **Model Loading Times**
- **Whisper Medium Model**: ~2-3 GB RAM, loads in 30-60 seconds
- **Speaker Diarization Models**: ~4-6 GB RAM, loads in 2-5 minutes
- **Initial Setup**: 10-15 minutes for first-time model downloads

### **Processing Performance**
- **Audio Processing**: 1-3x real-time (depending on file length and quality)
- **Transcription**: 2-5x real-time with Whisper medium model
- **Translation**: Near real-time for text translation
- **Speaker Diarization**: 3-10x real-time depending on audio complexity

### **Concurrent Users**
- **Recommended**: 2-5 concurrent users per server instance
- **Maximum**: 10 concurrent users (may require load balancing)
- **Scaling**: Horizontal scaling with load balancer for higher loads

---

## Security Requirements

### **Network Security**
- **Firewall**: Configure to allow HTTP (80), HTTPS (443), SSH (22)
- **SSL/TLS**: Required for production (Let's Encrypt or commercial certificate)
- **API Security**: Implement rate limiting and authentication

### **File Security**
- **Upload Validation**: File type and size restrictions
- **Temporary File Cleanup**: Automatic cleanup of processed files
- **Access Control**: Secure file storage and access

### **System Security**
- **Regular Updates**: Keep OS and dependencies updated
- **User Permissions**: Run application with limited privileges
- **Monitoring**: Log monitoring and alerting

---

## Deployment Architecture

### **Single Server Deployment**
```
┌─────────────────────────────────────┐
│           Web Server                │
│  ┌─────────────┐  ┌─────────────┐   │
│  │   Nginx     │  │   Flask     │   │
│  │  (Port 80)  │  │  (Port 5000)│   │
│  └─────────────┘  └─────────────┘   │
│  ┌─────────────┐  ┌─────────────┐   │
│  │   React     │  │   AI Models │   │
│  │  (Port 3000)│  │  (Whisper)  │   │
│  └─────────────┘  └─────────────┘   │
└─────────────────────────────────────┘
```

### **Production Deployment (Recommended)**
```
┌─────────────────────────────────────┐
│         Load Balancer               │
│        (Nginx/HAProxy)              │
└─────────────┬───────────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
┌───▼────┐         ┌────▼───┐
│Server 1│         │Server 2│
│(App 1) │         │(App 2) │
└────────┘         └────────┘
```

---

## Monitoring and Maintenance

### **System Monitoring**
- **CPU Usage**: Monitor during transcription processing
- **Memory Usage**: Track RAM consumption, especially during model loading
- **Disk Space**: Monitor upload folder and temporary files
- **Network**: Track upload/download bandwidth

### **Application Monitoring**
- **API Response Times**: Monitor transcription and translation endpoints
- **Error Rates**: Track failed transcriptions and system errors
- **User Activity**: Monitor concurrent users and processing queue

### **Log Management**
- **Application Logs**: Flask application logs
- **System Logs**: OS and service logs
- **Error Logs**: Transcription and translation error tracking
- **Access Logs**: User access and API usage

---

## Backup and Recovery

### **Data Backup**
- **Application Code**: Version control (Git)
- **Configuration Files**: Backup server configurations
- **User Data**: Backup processed files and results
- **Database**: If using database for user management

### **Disaster Recovery**
- **System Images**: Regular VM snapshots
- **Configuration Backup**: Automated backup of server configs
- **Recovery Procedures**: Documented recovery processes

---

## Cost Estimation

### **Cloud Provider Options**

#### **AWS EC2**
- **t3.xlarge**: 4 vCPU, 16 GB RAM, ~$150/month
- **c5.2xlarge**: 8 vCPU, 16 GB RAM, ~$300/month
- **Storage**: EBS SSD, ~$20-50/month

#### **Google Cloud Platform**
- **e2-standard-4**: 4 vCPU, 16 GB RAM, ~$120/month
- **n2-standard-8**: 8 vCPU, 32 GB RAM, ~$300/month

#### **Azure**
- **D4s v3**: 4 vCPU, 16 GB RAM, ~$140/month
- **D8s v3**: 8 vCPU, 32 GB RAM, ~$280/month

### **On-Premises**
- **Hardware**: $2,000-5,000 initial investment
- **Maintenance**: $200-500/month operational costs
- **Power**: $100-300/month electricity

---

## Setup Instructions

### **1. Server Provisioning**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y python3.8+ python3-pip python3-venv ffmpeg git curl wget build-essential libsndfile1-dev nginx supervisor
```

### **2. Application Deployment**
```bash
# Clone repository
git clone <repository-url>
cd bilingual-transcriber

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your configuration
```

### **3. Service Configuration**
```bash
# Configure Nginx
sudo cp nginx.conf /etc/nginx/sites-available/bilingual-transcriber
sudo ln -s /etc/nginx/sites-available/bilingual-transcriber /etc/nginx/sites-enabled/

# Configure Supervisor
sudo cp supervisor.conf /etc/supervisor/conf.d/bilingual-transcriber.conf

# Start services
sudo systemctl restart nginx
sudo supervisorctl reread
sudo supervisorctl update
```

---

## Troubleshooting

### **Common Issues**
1. **Out of Memory**: Increase RAM or optimize model loading
2. **Slow Processing**: Check CPU usage and consider upgrading
3. **File Upload Failures**: Verify disk space and file permissions
4. **Model Loading Errors**: Check internet connection for model downloads

### **Performance Optimization**
1. **Model Caching**: Keep models in memory for faster access
2. **File Cleanup**: Regular cleanup of temporary files
3. **Load Balancing**: Distribute load across multiple instances
4. **CDN**: Use CDN for static frontend assets

---

## Support and Maintenance

### **Regular Maintenance Tasks**
- **Weekly**: System updates and security patches
- **Monthly**: Performance monitoring and optimization
- **Quarterly**: Full system backup and recovery testing

### **Contact Information**
- **Technical Support**: [Your contact information]
- **Documentation**: [Repository URL]
- **Issues**: [Issue tracking system]

---

*This document should be updated as the application evolves and new requirements are identified.* 