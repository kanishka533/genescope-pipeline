import ReactNativeBlobUtil from 'react-native-blob-util';
import React, {useState} from 'react';
import {
  SafeAreaView,
  ScrollView,
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
  StatusBar,
} from 'react-native';
import {pick, keepLocalCopy} from '@react-native-documents/picker';

const API = 'https://genescope-pipeline.onrender.com';

export default function App() {
  const [register, setRegister] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [token, setToken] = useState('');
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<any>(null);
  const [result, setResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [page, setPage] = useState('Dashboard');

  async function request(path: string, options: any = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        ...(token ? {Authorization: `Bearer ${token}`} : {}),
        ...options.headers,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.error || data.message || 'Request failed',
      );
    }

    return data;
  }

  async function authenticate() {
    if (!email.trim() || !password) {
      Alert.alert('Error', 'Enter email and password.');
      return;
    }

    if (register && !name.trim()) {
      Alert.alert('Error', 'Enter your full name.');
      return;
    }

    setLoading(true);

    try {
      const data = await request(
        register ? '/register' : '/login',
        {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(
            register
              ? {name, email: email.trim(), password}
              : {email: email.trim(), password},
          ),
        },
      );

      if (register) {
        Alert.alert('Success', 'Account created. Please sign in.');
        setRegister(false);
        setPassword('');
      } else {
        const accessToken = data.access_token || data.token;

        if (!accessToken) {
          throw new Error('Login token not received.');
        }

        setToken(accessToken);
        setName(data.user?.name || data.name || email.split('@')[0]);
        setPage('Dashboard');
      }
    } catch (error: any) {
      Alert.alert('Authentication', error.message);
    } finally {
      setLoading(false);
    }
  }

  async function selectFile() {
    try {
      const files = await pick({
        allowMultiSelection: false,
        type: ['*/*'],
      });

      const selected = files[0];

      if (!/\.(fastq|fq)(\.gz)?$/i.test(selected.name || '')) {
        Alert.alert('Invalid file', 'Select a FASTQ or FQ file.');
        return;
      }

      const [localFile] = await keepLocalCopy({
        files: [
          {
            uri: selected.uri,
            fileName: selected.name || 'sample.fastq',
          },
        ],
        destination: 'cachesDirectory',
      });

      if (localFile.status !== 'success') {
        throw new Error('Unable to copy the selected FASTQ file.');
      }

      setFile({...selected, uri: localFile.localUri});
      setResult(null);
    } catch (error: any) {
      if (error.code !== 'OPERATION_CANCELED') {
        Alert.alert('File selection', error.message);
      }
    }
  }

  async function analyze() {
    if (!file) {
      Alert.alert('Select a FASTQ file first.');
      return;
    }

    setLoading(true);

    try {
      const filePath = decodeURIComponent(
        file.uri.replace(/^file:\/\//, '')
      );

      const exists = await ReactNativeBlobUtil.fs.exists(filePath);

      if (!exists) {
        throw new Error('Selected file could not be found.');
      }

      const response = await ReactNativeBlobUtil
        .config({timeout: 180000})
        .fetch(
          'POST',
          `${API}/upload`,
          {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'multipart/form-data',
          },
          [
            {
              name: 'file',
              filename: file.name,
              type: 'application/octet-stream',
              data: ReactNativeBlobUtil.wrap(filePath),
            },
          ],
        );

      const status = response.info().status;
      const data = response.json();

      if (status < 200 || status >= 300) {
        throw new Error(
          data.error || data.message || `HTTP ${status}`
        );
      }

      setResult(data.results || data.result || data);
      Alert.alert('Success', 'FASTQ analysis completed.');
    } catch (error: any) {
      Alert.alert('Upload Details', error.message || String(error));
    } finally {
      setLoading(false);
    }
  }

  async function loadHistory() {
    setPage('History');
    setLoading(true);

    try {
      const data = await request('/history');

      const records = Array.isArray(data)
        ? data
        : data.history || data.analyses || [];

      setHistory(records);
    } catch (error: any) {
      Alert.alert('History', error.message);
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    setToken('');
    setPassword('');
    setFile(null);
    setResult(null);
    setHistory([]);
    setPage('Dashboard');
  }

  const metrics = [
    ['Total Reads', 'reads', ''],
    ['Total Bases', 'total_bases', ''],
    ['GC Content', 'gc_content', '%'],
    ['Mean Phred Score', 'quality_score', ''],
    ['Ambiguous Bases', 'ambiguous_bases', ''],
    ['Average Read Length', 'average_read_length', ''],
    ['Q20', 'q20', '%'],
    ['Q30', 'q30', '%'],
  ];

  function qualityCharts(data: any) {
    const clamp = (value: any) =>
      Math.max(0, Math.min(100, Number(value) || 0));

    const gc = clamp(data.gc_content);

    return (
      <View>
        <View style={styles.card}>
          <Text style={styles.eyebrow}>BASE COMPOSITION</Text>
          <Text style={styles.sectionTitle}>GC Content</Text>

          <View style={styles.chartRow}>
            <View style={styles.donut}>
              {Array.from({length: 100}, (_, i) => {
                const angle = i * Math.PI * 2 / 100;

                return (
                  <View
                    key={i}
                    style={{
                      position: 'absolute',
                      width: 9,
                      height: 9,
                      borderRadius: 5,
                      left: 65 + 56 * Math.sin(angle) - 4.5,
                      top: 65 - 56 * Math.cos(angle) - 4.5,
                      backgroundColor:
                        i < gc ? '#2dd4bf' : '#294158',
                    }}
                  />
                );
              })}
              <Text style={styles.donutValue}>{gc}%</Text>
              <Text style={styles.description}>GC</Text>
            </View>

            <View style={{flex: 1, marginLeft: 20}}>
              <Text style={styles.legend}>GC bases: {gc}%</Text>
              <Text style={styles.description}>
                Other bases: {Number((100 - gc).toFixed(2))}%
              </Text>
            </View>
          </View>
        </View>

        <View style={styles.card}>
          <Text style={styles.eyebrow}>QUALITY CONTROL</Text>
          <Text style={styles.sectionTitle}>Sequencing Quality</Text>

          {[
            ['Q20', data.q20],
            ['Q30', data.q30],
          ].map(([label, value]) => (
            <View key={String(label)} style={{marginTop: 16}}>
              <View style={styles.chartLabelRow}>
                <Text style={styles.description}>{label}</Text>
                <Text style={styles.legend}>{clamp(value)}%</Text>
              </View>
              <View style={styles.track}>
                <View style={[
                  styles.fill,
                  {width: `${clamp(value)}%`},
                ]} />
              </View>
            </View>
          ))}
        </View>

        <View style={styles.card}>
          <Text style={styles.eyebrow}>READ STATISTICS</Text>
          <Text style={styles.sectionTitle}>Base Distribution</Text>

          {[
            ['Total bases', Number(data.total_bases) || 0],
            ['Ambiguous bases', Number(data.ambiguous_bases) || 0],
          ].map(([label, value], index) => (
            <View key={String(label)} style={{marginTop: 16}}>
              <View style={styles.chartLabelRow}>
                <Text style={styles.description}>{label}</Text>
                <Text style={styles.legend}>{value}</Text>
              </View>
              <View style={styles.track}>
                <View style={[
                  styles.fill,
                  {
                    width: `${clamp(
                      Number(value) /
                      Math.max(1, Number(data.total_bases) || 0) * 100
                    )}%`,
                    backgroundColor: index === 0 ? '#38bdf8' : '#fbbf24',
                  },
                ]} />
              </View>
            </View>
          ))}
        </View>
      </View>
    );
  }

  function metricCards(data: any) {
    return (
      <View style={styles.grid}>
        {metrics.map(([label, key, suffix]) => (
          <View key={key} style={styles.metric}>
            <Text style={styles.metricLabel}>{label}</Text>
            <Text style={styles.metricValue}>
              {typeof data?.[key] === 'number'
                ? Number(data[key].toFixed(2)).toLocaleString() + suffix
                : 'â€”'}
            </Text>
          </View>
        ))}
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.screen}>
      <StatusBar
        backgroundColor="#080f1e"
        barStyle="light-content"
      />

      {!token ? (
        <ScrollView contentContainerStyle={styles.authContainer}>
          <Text style={styles.logo}>DNA / GS</Text><Text style={styles.brand}>GeneScope</Text>
          <Text style={styles.subtitle}>
            GENOMIC INTELLIGENCE
          </Text>

          <View style={styles.card}>
            <Text style={styles.heading}>
              {register ? 'Create account' : 'Welcome back!'}
            </Text>

            {register && (
              <TextInput
                style={styles.input}
                placeholder="Full name"
                placeholderTextColor="#7890a8"
                value={name}
                onChangeText={setName}
              />
            )}

            <TextInput
              style={styles.input}
              placeholder="Email address"
              placeholderTextColor="#7890a8"
              keyboardType="email-address"
              autoCapitalize="none"
              value={email}
              onChangeText={setEmail}
            />

            <TextInput
              style={styles.input}
              placeholder="Password"
              placeholderTextColor="#7890a8"
              secureTextEntry
              value={password}
              onChangeText={setPassword}
            />

            <TouchableOpacity
              style={styles.button}
              onPress={authenticate}
              disabled={loading}>
              <Text style={styles.buttonText}>
                {loading
                  ? 'Please wait...'
                  : register
                  ? 'Create Account'
                  : 'Sign In'}
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              onPress={() => {
                setRegister(!register);
                setPassword('');
              }}>
              <Text style={styles.link}>
                {register
                  ? 'Already have an account? Sign in'
                  : "Don't have an account? Register"}
              </Text>
            </TouchableOpacity>
          </View>

          <Text style={styles.footer}>
            GENESCOPE / SEQUENCE ANALYTICS
          </Text>
        </ScrollView>
      ) : (
        <>
          <View style={styles.header}>
            <Text style={styles.headerTitle}>GeneScope</Text>
            <Text style={styles.headerSubtitle}>
              Welcome, {name}
            </Text>
          </View>

          <View style={styles.navigation}>
            <TouchableOpacity
              onPress={() => setPage('Dashboard')}>
              <Text style={[styles.navText, page === "Dashboard" && styles.activeNav]}>Dashboard</Text>
            </TouchableOpacity>

            <TouchableOpacity onPress={loadHistory}>
              <Text style={[styles.navText, page === "History" && styles.activeNav]}>History</Text>
            </TouchableOpacity>

            <TouchableOpacity onPress={logout}>
              <Text style={styles.logout}>Logout</Text>
            </TouchableOpacity>
          </View>

          <ScrollView contentContainerStyle={styles.content}>
            {page === 'Dashboard' ? (
              <>
                <Text style={styles.heading}>
                  Sequence Analysis
                </Text>

                <View style={styles.card}>
                  <Text style={styles.sectionTitle}>
                    Upload FASTQ File
                  </Text>

                  <Text style={styles.description}>
                    Analyze sequencing quality, GC content and
                    biological metrics.
                  </Text>

                  <TouchableOpacity
                    style={styles.secondaryButton}
                    onPress={selectFile}
                    disabled={loading}>
                    <Text style={styles.secondaryText}>
                      Choose FASTQ File
                    </Text>
                  </TouchableOpacity>

                  <Text style={styles.filename}>
                    {file?.name || 'No file selected'}
                  </Text>

                  <TouchableOpacity
                    style={styles.button}
                    onPress={analyze}
                    disabled={loading}>
                    <Text style={styles.buttonText}>
                      {loading ? 'Analyzing...' : 'Analyze Sequence'}
                    </Text>
                  </TouchableOpacity>
                </View>

                {result && (
                  <>
                    <Text style={styles.heading}>
                      Analysis Results
                    </Text>
                    {metricCards(result)}
                    {qualityCharts(result)}
                  </>
                )}
              </>
            ) : (
              <>
                <Text style={styles.heading}>
                  Analysis History
                </Text>

                {!loading && history.length === 0 && (
                  <Text style={styles.description}>
                    No analysis records found.
                  </Text>
                )}

                {history.map((item, index) => (
                  <View
                    key={String(item.id || index)}
                    style={styles.card}>
                    <Text style={styles.sectionTitle}>
                      {item.filename || item.file_name || 'Analysis'}
                    </Text>

                    <Text style={styles.description}>
                      {item.created_at || item.date || ''}
                    </Text>

                    {metricCards(item.results || item.result || item)}
                  </View>
                ))}
              </>
            )}

            {loading && (
              <ActivityIndicator
                size="large"
                color="#2dd4bf"
                style={{margin: 20}}
              />
            )}
          </ScrollView>
        </>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: '#080f1e',
  },
  authContainer: {
    flexGrow: 1,
    justifyContent: 'center',
    padding: 24,
  },
  logo: {
    color: '#5eead4',
    backgroundColor: '#123c46',
    borderRadius: 20,
    alignSelf: 'center',
    padding: 20,
    fontSize: 22,
    fontWeight: 'bold',
    letterSpacing: 3,
    marginBottom: 20,
  },
  brand: {
    fontSize: 42,
    fontWeight: 'bold',
    color: '#f0f9ff',
    textAlign: 'center',
    letterSpacing: -1,
  },
  subtitle: {
    textAlign: 'center',
    color: '#2dd4bf',
    fontSize: 11,
    letterSpacing: 3,
    marginTop: 8,
    marginBottom: 32,
  },
  card: {
    backgroundColor: '#111f32',
    padding: 20,
    borderRadius: 20,
    marginBottom: 18,
    borderWidth: 1,
    borderColor: '#244252',
  },
  heading: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#f0f9ff',
    marginBottom: 18,
  },
  input: {
    borderWidth: 1,
    borderColor: '#294158',
    borderRadius: 14,
    padding: 16,
    marginBottom: 14,
    color: '#f0f9ff',
    backgroundColor: '#0b1525',
    fontSize: 15,
  },
  button: {
    backgroundColor: '#2dd4bf',
    padding: 17,
    borderRadius: 14,
    alignItems: 'center',
    marginTop: 8,
  },
  buttonText: {
    color: '#052c32',
    fontWeight: 'bold',
    fontSize: 16,
  },
  link: {
    color: '#5eead4',
    textAlign: 'center',
    marginTop: 20,
    fontWeight: '500',
  },
  footer: {
    textAlign: 'center',
    color: '#7894aa',
    fontSize: 10,
    letterSpacing: 2,
    marginTop: 15,
  },
  header: {
    backgroundColor: '#080f1e',
    padding: 24,
  },
  headerTitle: {
    color: '#f0f9ff',
    fontSize: 32,
    fontWeight: 'bold',
    letterSpacing: -1,
  },
  headerSubtitle: {
    color: '#5eead4',
    marginTop: 6,
    fontSize: 14,
  },
  navigation: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
    padding: 8,
    marginHorizontal: 18,
    borderRadius: 16,
    backgroundColor: '#111f32',
  },
  navText: {
    color: '#94a3b8',
    fontWeight: 'bold',
    padding: 10,
  },
  activeNav: {
    color: '#5eead4',
    backgroundColor: '#16434c',
    borderRadius: 10,
  },
  logout: {
    color: '#fb7185',
    fontWeight: 'bold',
    padding: 10,
  },
  content: {
    padding: 18,
    paddingBottom: 40,
  },
  sectionTitle: {
    fontSize: 19,
    fontWeight: 'bold',
    color: '#f0f9ff',
    marginBottom: 10,
  },
  description: {
    color: '#94a3b8',
    lineHeight: 21,
    marginBottom: 8,
  },
  secondaryButton: {
    borderWidth: 1,
    borderColor: '#2dd4bf',
    backgroundColor: '#12343e',
    padding: 15,
    borderRadius: 14,
    alignItems: 'center',
  },
  secondaryText: {
    color: '#5eead4',
    fontWeight: 'bold',
  },
  filename: {
    color: '#a9bbcd',
    marginVertical: 12,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  metric: {
    width: '48%',
    backgroundColor: '#111f32',
    padding: 17,
    borderRadius: 18,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#244252',
  },
  metricLabel: {
    fontSize: 12,
    color: '#94a3b8',
    marginBottom: 10,
  },
  metricValue: {
    fontSize: 27,
    color: '#5eead4',
    fontWeight: 'bold',
  },
  eyebrow: {
    color: '#2dd4bf',
    fontSize: 10,
    fontWeight: 'bold',
    letterSpacing: 2,
    marginBottom: 8,
  },
  chartRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 12,
  },
  donut: {
    width: 130,
    height: 130,
    alignItems: 'center',
    justifyContent: 'center',
  },
  donutValue: {
    color: '#f0f9ff',
    fontSize: 26,
    fontWeight: 'bold',
  },
  legend: {
    color: '#5eead4',
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  chartLabelRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  track: {
    height: 10,
    borderRadius: 10,
    backgroundColor: '#294158',
    overflow: 'hidden',
  },
  fill: {
    height: 10,
    borderRadius: 10,
    backgroundColor: '#2dd4bf',
  },
});
