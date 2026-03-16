import axios from 'axios';
import { Audio, ResizeMode, Video } from 'expo-av';
import * as ImagePicker from 'expo-image-picker';
import { LinearGradient } from 'expo-linear-gradient';
import React, { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Alert, Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';

// 🔴 PASTE YOUR NGROK URL FROM COLAB HERE
const API_URL = 'https://unrepining-unrelishable-shantell.ngrok-free.dev'; 
const FARMER_IMAGE = 'https://i.ibb.co/Ygfy9FL/guru-jpeg.jpg'; 

export default function App() {
  const [response, setResponse] = useState<string | null>(null);
  const [loadingText, setLoadingText] = useState<string | null>(null);w
  const [isRecording, setIsRecording] = useState(false);
  const recordingRef = useRef<Audio.Recording | null>(null);

  useEffect(() => {
    (async () => {
      await Audio.requestPermissionsAsync();
      await Audio.setAudioModeAsync({ playsInSilentModeIOS: true });
    })();
  }, []);

  async function startRecording() {
    try {
      if (recordingRef.current) await stopRecording();
      setIsRecording(true);
      await Audio.setAudioModeAsync({ allowsRecordingIOS: true, playsInSilentModeIOS: true });
      const { recording } = await Audio.Recording.createAsync(Audio.RecordingOptionsPresets.HIGH_QUALITY);
      recordingRef.current = recording;
    } catch (err) { setIsRecording(false); }
  }

  async function stopRecording() {
    setIsRecording(false);
    const recording = recordingRef.current;
    if (!recording) return;
    await recording.stopAndUnloadAsync();
    const uri = recording.getURI(); 
    recordingRef.current = null;
    
    if (uri) {
      const formData = new FormData();
      formData.append('file', { uri: uri, type: 'audio/wav', name: 'voice.wav' } as any);
      processRequest(`${API_URL}/talk`, formData, "Generating AI Avatar...");
    }
  }

  const pickImage = async () => {
    let result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [4, 3],
      quality: 0.5,
    });

    if (!result.canceled) {
      const uri = result.assets[0].uri;
      const formData = new FormData();
      formData.append('file', { uri: uri, type: 'image/jpeg', name: 'crop.jpg' } as any);
      processRequest(`${API_URL}/analyze-crop`, formData, "Scanning Crop...");
    }
  };

  async function processRequest(endpoint: string, payload: any, loadMsg: string) {
    setLoadingText(loadMsg);
    setVideoUrl(null); 
    setResponse(null);

    try {
      const res = await axios.post(endpoint, payload, { 
        headers: { 'Content-Type': 'multipart/form-data' }, 
        timeout: 120000 
      });

      if (res.data.error) {
        Alert.alert("Error", res.data.error);
      } else {
        setResponse(res.data.bot_text);
        if (res.data.video_url) {
            setVideoUrl(`${API_URL}${res.data.video_url}`);
        }
      }
    } catch (error) { 
        Alert.alert("Error", "Server took too long. Check if Colab Ngrok URL is updated."); 
    } 
    finally { setLoadingText(null); }
  }

  return (
    <View style={styles.container}>
      <LinearGradient colors={['#2E7D32', '#4CAF50']} style={styles.header}>
        <Text style={styles.appTitle}>🌾 விவசாய நண்பன்</Text> 
      </LinearGradient>

      <ScrollView contentContainerStyle={styles.content}>
        <View style={styles.avatarCard}>
            {videoUrl ? (
                <Video
                    style={styles.avatarMedia}
                    source={{ uri: videoUrl }}
                    useNativeControls
                    resizeMode={ResizeMode.COVER}
                    shouldPlay={true}
                    onPlaybackStatusUpdate={status => {
                        if ('didJustFinish' in status && status.didJustFinish) setVideoUrl(null);
                    }}
                />
            ) : (
                <Image source={{ uri: FARMER_IMAGE }} style={styles.avatarMedia} />
            )}

            {loadingText && (
                <View style={styles.loadingOverlay}>
                    <ActivityIndicator size="large" color="#FFF" />
                    <Text style={{color: 'white', marginTop: 10}}>{loadingText}</Text>
                </View>
            )}
        </View>

        {response && (
            <View style={styles.botBubble}>
                <Text style={styles.botLabel}>Ramu Kaka:</Text>
                <Text style={styles.botText}>{response}</Text>
            </View>
        )}
      </ScrollView>

      <View style={styles.footer}>
        <TouchableOpacity style={styles.actionBtn} onPress={pickImage}>
            <Text style={styles.btnText}>📷 Scan Crop</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={[styles.micButton, isRecording && styles.micButtonActive]} onPressIn={startRecording} onPressOut={stopRecording}>
            <Text style={styles.micIcon}>{isRecording ? "🔴" : "🎙️"}</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#E8F5E9' },
  header: { padding: 30, paddingTop: 50, alignItems: 'center', borderBottomLeftRadius: 30, borderBottomRightRadius: 30 },
  appTitle: { color: 'white', fontSize: 24, fontWeight: 'bold' },
  content: { padding: 20, paddingBottom: 100 },
  avatarCard: { alignItems: 'center', marginBottom: 20 },
  avatarMedia: { width: 280, height: 280, borderRadius: 20, borderWidth: 4, borderColor: '#2E7D32', backgroundColor: '#000' },
  loadingOverlay: { position: 'absolute', width: 280, height: 280, backgroundColor: 'rgba(0,0,0,0.7)', justifyContent: 'center', alignItems: 'center', borderRadius: 20 },
  botBubble: { backgroundColor: 'white', padding: 20, borderRadius: 15, elevation: 3 },
  botLabel: { fontWeight: 'bold', color: '#E65100', marginBottom: 5 },
  botText: { fontSize: 18, color: '#333', lineHeight: 26 },
  footer: { flexDirection: 'row', justifyContent: 'space-around', padding: 20, position: 'absolute', bottom: 0, width: '100%', backgroundColor: '#FFF', borderTopWidth: 1, borderColor: '#DDD', alignItems: 'center' },
  actionBtn: { backgroundColor: '#2E7D32', paddingVertical: 15, paddingHorizontal: 25, borderRadius: 25 },
  btnText: { color: 'white', fontSize: 16, fontWeight: 'bold' },
  micButton: { width: 60, height: 60, borderRadius: 30, backgroundColor: '#4CAF50', justifyContent: 'center', alignItems: 'center', elevation: 5 },
  micButtonActive: { backgroundColor: '#F44336' },
  micIcon: { fontSize: 24 },
});