import { StatusBar } from "expo-status-bar";
import { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  BackHandler,
  Image,
  Linking,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import WebView, { type WebViewNavigation } from "react-native-webview";

const MODEM_SITE_URL =
  process.env.EXPO_PUBLIC_SITE_URL?.replace(/\/+$/, "") ||
  "http://localhost:8000";
const MODEM_ORIGIN = new URL(MODEM_SITE_URL).origin;
const NAVY = "#092c46";
const BLUE = "#008bc8";

export default function App() {
  const webView = useRef<WebView<{}> | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [progress, setProgress] = useState(0);
  const [canGoBack, setCanGoBack] = useState(false);

  useEffect(() => {
    if (Platform.OS !== "android") return;
    const subscription = BackHandler.addEventListener(
      "hardwareBackPress",
      () => {
        if (!canGoBack) return false;
        webView.current?.goBack();
        return true;
      },
    );
    return () => subscription.remove();
  }, [canGoBack]);

  const handleNavigation = (request: WebViewNavigation) => {
    if (request.url === "about:blank") return true;
    try {
      const target = new URL(request.url);
      if (target.origin === MODEM_ORIGIN) return true;
      if (target.protocol === "https:" || target.protocol === "mailto:" || target.protocol === "tel:") {
        void Linking.openURL(request.url).catch(() => {
          setLoadError("Impossible d’ouvrir ce lien sur l’iPhone.");
        });
      }
    } catch {
      setLoadError("Cette adresse ne peut pas être ouverte.");
    }
    return false;
  };

  const retry = () => {
    setLoadError("");
    setLoading(true);
    webView.current?.reload();
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <StatusBar style="light" />
      <View style={styles.header}>
        <Image
          source={require("./assets/modem-logo.png")}
          style={styles.logo}
          resizeMode="contain"
          accessibilityLabel="MODEM — Mouvement des Entreprises du Maroc"
        />
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Actualiser le site MODEM"
          onPress={retry}
          style={({ pressed }) => [styles.refreshButton, pressed && styles.pressed]}
        >
          <Text style={styles.refreshIcon}>↻</Text>
          <Text style={styles.refreshLabel}>Actualiser</Text>
        </Pressable>
      </View>
      <View style={styles.webContainer}>
        {progress > 0 && progress < 1 && !loadError ? (
          <View style={styles.progressTrack}>
            <View style={[styles.progressFill, { width: `${progress * 100}%` }]} />
          </View>
        ) : null}
        <WebView
          ref={webView}
          source={{ uri: MODEM_SITE_URL }}
          style={styles.webView}
          originWhitelist={["http://*", "https://*"]}
          onShouldStartLoadWithRequest={handleNavigation}
          onLoadStart={() => {
            setLoading(true);
            setLoadError("");
          }}
          onLoadProgress={(event) => setProgress(event.nativeEvent.progress)}
          onNavigationStateChange={(navigation) => setCanGoBack(navigation.canGoBack)}
          onLoadEnd={() => setLoading(false)}
          onError={(event) => {
            setLoading(false);
            setLoadError(event.nativeEvent.description);
          }}
          onHttpError={(event) => {
            if (event.nativeEvent.statusCode >= 500) {
              setLoading(false);
              setLoadError(`Le site MODEM a répondu avec l’erreur ${event.nativeEvent.statusCode}.`);
            }
          }}
          onContentProcessDidTerminate={() => webView.current?.reload()}
          onRenderProcessGone={() => webView.current?.reload()}
          javaScriptEnabled
          domStorageEnabled
          sharedCookiesEnabled
          thirdPartyCookiesEnabled
          allowsBackForwardNavigationGestures
          pullToRefreshEnabled
          setSupportMultipleWindows={false}
          startInLoadingState
          renderLoading={() => (
            <View style={styles.loading}>
              <ActivityIndicator size="large" color={BLUE} />
              <Text style={styles.loadingText}>Connexion à MODEM…</Text>
            </View>
          )}
        />
        {loading && !loadError ? (
          <View style={styles.loadingOverlay} pointerEvents="none">
            <ActivityIndicator size="large" color={BLUE} />
            <Text style={styles.loadingText}>Connexion à MODEM…</Text>
          </View>
        ) : null}
        {loadError ? (
          <View style={styles.errorScreen}>
            <Text style={styles.errorMark}>MODEM</Text>
            <Text style={styles.errorTitle}>Le site ne répond pas.</Text>
            <Text style={styles.errorText}>
              Vérifiez que l’iPhone et l’ordinateur utilisent le même Wi-Fi et
              que le serveur MODEM est lancé sur le PC.
            </Text>
            <Text selectable style={styles.address}>{MODEM_SITE_URL}</Text>
            <Pressable
              accessibilityRole="button"
              onPress={retry}
              style={({ pressed }) => [styles.retryButton, pressed && styles.pressed]}
            >
              <Text style={styles.retryLabel}>Réessayer</Text>
            </Pressable>
          </View>
        ) : null}
      </View>
      <View style={styles.footer}>
        <View style={styles.onlineDot} />
        <Text style={styles.footerText}>LE RÉSEAU DES ENTREPRISES MAROCAINES</Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: NAVY,
  },
  header: {
    height: 68,
    paddingHorizontal: 15,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    backgroundColor: "#ffffff",
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: "#e5ebee",
  },
  logo: {
    width: 185,
    height: 54,
  },
  refreshButton: {
    minWidth: 42,
    minHeight: 44,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 6,
  },
  refreshIcon: {
    color: NAVY,
    fontSize: 24,
    lineHeight: 26,
  },
  refreshLabel: {
    color: NAVY,
    fontSize: 9,
    fontWeight: "600",
  },
  pressed: {
    opacity: 0.65,
  },
  webContainer: {
    flex: 1,
    backgroundColor: "#f5f7f7",
  },
  webView: {
    flex: 1,
    backgroundColor: "#f5f7f7",
  },
  progressTrack: {
    height: 2,
    backgroundColor: "#e3e9ec",
  },
  progressFill: {
    height: 2,
    backgroundColor: BLUE,
  },
  loading: {
    ...StyleSheet.absoluteFill,
    alignItems: "center",
    justifyContent: "center",
    gap: 12,
    backgroundColor: "#ffffff",
  },
  loadingOverlay: {
    ...StyleSheet.absoluteFill,
    alignItems: "center",
    justifyContent: "center",
    gap: 12,
    backgroundColor: "#ffffff",
  },
  loadingText: {
    color: NAVY,
    fontSize: 13,
  },
  errorScreen: {
    ...StyleSheet.absoluteFill,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 28,
    backgroundColor: "#ffffff",
  },
  errorMark: {
    marginBottom: 18,
    color: BLUE,
    fontSize: 15,
    fontWeight: "800",
    letterSpacing: 4,
  },
  errorTitle: {
    color: NAVY,
    fontSize: 23,
    fontWeight: "700",
  },
  errorText: {
    marginTop: 10,
    color: "#62727c",
    fontSize: 14,
    lineHeight: 21,
    textAlign: "center",
  },
  address: {
    marginTop: 18,
    color: BLUE,
    fontSize: 12,
    textAlign: "center",
  },
  retryButton: {
    marginTop: 21,
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 3,
    backgroundColor: NAVY,
  },
  retryLabel: {
    color: "#ffffff",
    fontSize: 14,
    fontWeight: "700",
  },
  footer: {
    height: 29,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 7,
    backgroundColor: NAVY,
  },
  onlineDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: "#55c8a7",
  },
  footerText: {
    color: "#c5d5de",
    fontSize: 8,
    fontWeight: "600",
    letterSpacing: 1,
  },
});
