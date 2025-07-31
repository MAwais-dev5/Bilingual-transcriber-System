# Model Loading Guide - Bilingual Transcription System

## Overview

This guide helps you understand and resolve model loading issues in the Bilingual Transcription System. Large AI models require significant system resources and may take time to load, especially on first run.

## System Requirements

### Minimum Requirements
- **RAM**: 4GB available memory
- **Disk Space**: 5GB free space
- **Internet**: Stable connection for initial model download
- **CPU**: Multi-core processor recommended

### Recommended Requirements
- **RAM**: 8GB or more
- **Disk Space**: 10GB free space
- **GPU**: CUDA-compatible GPU (optional, for faster processing)
- **Internet**: High-speed connection

## Model Sizes and Resource Usage

| Model Size | Disk Space | RAM Usage | Loading Time | Accuracy |
|------------|------------|-----------|--------------|----------|
| Tiny       | 0.1GB      | 1GB       | 30 seconds   | Basic    |
| Base       | 0.2GB      | 1.5GB     | 1 minute     | Good     |
| Small      | 0.5GB      | 2.5GB     | 2 minutes    | Better   |
| Medium     | 1.5GB      | 4GB       | 3-5 minutes  | Best     |
| Large      | 3GB        | 8GB       | 5-10 minutes | Excellent |

## Common Issues and Solutions

### 1. Timeout Errors

**Symptoms**: Request times out after 30 seconds or 5 minutes

**Causes**:
- Large model loading for first time
- Slow internet connection
- Insufficient system resources

**Solutions**:
- Wait 5-10 minutes for initial model download
- Use smaller model size (Settings → Model Size)
- Check internet connection
- Close other applications to free memory

### 2. Disk Space Errors

**Symptoms**: "Insufficient disk space" error

**Solutions**:
- Free up disk space (delete unnecessary files)
- Clear temporary files and downloads
- Move large files to external storage
- Use smaller model size

### 3. Memory Errors

**Symptoms**: "Out of memory" or system becomes unresponsive

**Solutions**:
- Close other applications
- Restart your computer
- Use smaller model size
- Check Task Manager for memory-intensive processes

### 4. Network Errors

**Symptoms**: Connection timeout or download failures

**Solutions**:
- Check internet connection
- Try again in a few minutes
- Use a different network if possible
- Check firewall settings

## Using the System Monitor

The System Monitor provides real-time information about your system resources:

1. **Open System Monitor**: Click the "System Monitor" button in the header
2. **Check Resources**: Monitor disk space and memory usage
3. **Model Status**: See if models are loading or ready
4. **Follow Recommendations**: The monitor provides specific suggestions

## Best Practices

### For First-Time Users
1. **Start Small**: Use "Base" or "Small" model size initially
2. **Be Patient**: First model download may take 5-10 minutes
3. **Monitor Resources**: Use System Monitor to check available resources
4. **Close Applications**: Free up memory before starting

### For Regular Users
1. **Use Cached Models**: Once downloaded, models load faster
2. **Choose Appropriate Size**: Balance accuracy vs. speed
3. **Monitor System**: Keep an eye on resource usage
4. **Regular Cleanup**: Clear old files periodically

## Troubleshooting Steps

### Step 1: Check System Resources
1. Open System Monitor
2. Verify sufficient disk space (>5GB)
3. Check available memory (>4GB)
4. Ensure stable internet connection

### Step 2: Try Smaller Model
1. Go to Settings
2. Change Model Size to "Base" or "Small"
3. Try transcription again

### Step 3: Restart Application
1. Close the application completely
2. Wait 30 seconds
3. Restart the application
4. Try again

### Step 4: Clear Cache (Advanced)
1. Close the application
2. Navigate to `~/.cache/whisper` (Linux/Mac) or `%USERPROFILE%\.cache\whisper` (Windows)
3. Delete old model files (optional)
4. Restart application

### Step 5: Check Network
1. Test internet connection
2. Try accessing other websites
3. Check firewall settings
4. Try different network if possible

## Error Messages Explained

| Error Message | Meaning | Solution |
|---------------|---------|----------|
| "Request timed out" | Operation took too long | Wait and retry, use smaller model |
| "Insufficient disk space" | Not enough storage | Free up disk space |
| "Out of memory" | Not enough RAM | Close applications, restart |
| "Model loading failed" | Model download/load error | Check internet, try smaller model |
| "Network error" | Connection problem | Check internet connection |

## Performance Tips

### For Faster Loading
- Use SSD storage if available
- Ensure stable internet connection
- Close unnecessary applications
- Use smaller model sizes for quick results

### For Better Accuracy
- Use larger model sizes (Medium/Large)
- Ensure good audio quality
- Use appropriate language settings
- Enable noise reduction

## Getting Help

If you continue to experience issues:

1. **Check System Monitor** for specific resource issues
2. **Try smaller model sizes** in Settings
3. **Restart the application** completely
4. **Check this guide** for specific error solutions
5. **Contact support** with specific error messages

## Technical Details

### Model Storage Location
- **Windows**: `%USERPROFILE%\.cache\whisper`
- **Linux/Mac**: `~/.cache/whisper`

### Environment Variables
The system uses these environment variables:
- `WHISPER_CACHE_DIR`: Model cache directory
- `TORCH_HOME`: PyTorch cache directory

### Model Files
- Models are downloaded once and cached locally
- Subsequent runs use cached models (faster loading)
- Models are automatically cleaned up after 30 days

---

**Note**: Model loading times vary significantly based on your system specifications and internet connection. The first run will always take longer as models need to be downloaded. 