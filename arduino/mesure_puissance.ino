C++
// Chaine de mesure monophasee et correction du facteur de puissance
// Acquisition Arduino Uno : CAN 10 bits, Te = 500 us, delai = 112 us, N = 400
// Note : Code issu de la conception theorique (non teste sur maquette physique).

const float V_REF = 2.5;        // Reference de decalage (V)
const float K_DIV = 11.0;       // Rapport du diviseur (100k + 10k) / 10k
const float R_SH  = 1.0;        // Shunt de courant (ohm)
const float GAIN  = 3.0;        // Gain de l'ampli inverseur (-30k / 10k)
const float T_E   = 500e-6;     // Periode d'echantillonnage (s)
const float DT    = 112e-6;     // Delai entre lecture A0 et A1 (s)
const float RATIO = DT / T_E;   // ~0.224
const int   N     = 400;        // 10 periodes a 50 Hz

const int PIN_U = A0;           // Sortie diviseur vA
const int PIN_I = A1;           // Sortie MCP6002 vS

float lireTension(int pin) {
  int code = analogRead(pin);
  float v = code * (5.0 / 1024.0);
  return K_DIV * (v - V_REF);
}

float lireCourant(int pin) {
  int code = analogRead(pin);
  float v = code * (5.0 / 1024.0);
  return (V_REF - v) / (GAIN * R_SH);
}

void setup() {
  Serial.begin(115200);
}

void loop() {
  double sumU = 0, sumI = 0, sumU2 = 0, sumI2 = 0, sumP = 0;

  float u_prev = lireTension(PIN_U);
  unsigned long t_next = micros() + 500;

  for (int k = 0; k < N; k++) {
    float i_k = lireCourant(PIN_I);

    while (micros() < t_next) {} // Attente de la periode Te = 500 us
    float u_curr = lireTension(PIN_U);
    t_next += 500;

    // 1. Interpolation pour corriger le delai DT entre A0 et A1
    float u_interp = u_prev + RATIO * (u_curr - u_prev);
    // 2. Retrait de la chute de tension aux bornes du shunt
    float u_ch = u_interp - R_SH * i_k;

    sumU  += u_ch;
    sumI  += i_k;
    sumU2 += u_ch * u_ch;
    sumI2 += i_k * i_k;
    sumP  += u_ch * i_k;

    u_prev = u_curr;
  }

  double u_moy = sumU / N;
  double i_moy = sumI / N;

  double U  = sqrt(max(0.0, (sumU2 / N) - u_moy * u_moy));
  double I  = sqrt(max(0.0, (sumI2 / N) - i_moy * i_moy));
  double P  = (sumP / N) - u_moy * i_moy;
  double S  = U * I;
  double Q  = sqrt(max(0.0, S * S - P * P));
  double FP = (S > 0) ? (P / S) : 0.0;

  Serial.print("U = "); Serial.print(U, 2); Serial.print(" V | ");
  Serial.print("I = "); Serial.print(I, 3); Serial.print(" A | ");
  Serial.print("P = "); Serial.print(P, 2); Serial.print(" W | ");
  Serial.print("|Q| = "); Serial.print(Q, 2); Serial.print(" var | ");
  Serial.print("S = "); Serial.print(S, 2); Serial.print(" VA | ");
  Serial.print("FP = "); Serial.println(FP, 3);

  delay(2000);
}
