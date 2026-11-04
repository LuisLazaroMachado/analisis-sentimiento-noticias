"""
Baseline basado en léxico para clasificar el tono de noticias en español.

Usa dos diccionarios (palabras positivas y negativas), con manejo básico de
negaciones e intensificadores y doble peso para el título. Devuelve un
"balance" normalizado por longitud; el tono sale de compararlo con un umbral.
"""

import re

import numpy as np
import pandas as pd

# Umbral con el que se definió originalmente el baseline. Ver calibrar_umbral.py.
UMBRAL_ORIGINAL = 0.5


def predecir_por_umbral(balance, umbral):
    """Convierte balances numéricos en etiquetas Positivo / Neutro / Negativo."""
    balance = np.asarray(balance)
    return np.where(balance > umbral, "Positivo",
           np.where(balance < -umbral, "Negativo", "Neutro"))


class AnalizadorLexicon:
    def __init__(self):
        # Diccionario de palabras positivas en español
        self.palabras_positivas = {
            'ganancia', 'ganancias', 'éxito', 'logro', 'victoria', 'triunfo',
            'crecimiento', 'incremento', 'aumento', 'mejora', 'beneficio',
            'positivo', 'bueno', 'excelente', 'favorable', 'óptimo',
            'solución', 'acuerdo', 'paz', 'apoyo', 'ayuda', 'colaboración',
            'desarrollo', 'progreso', 'avance', 'innovación', 'premio',
            'aprobado', 'recuperación', 'estabilidad', 'confianza'
        }

        # Diccionario de palabras negativas
        self.palabras_negativas = {
            'crisis', 'problema', 'conflicto', 'déficit', 'pérdida',
            'negativo', 'malo', 'grave', 'crítico', 'peligroso',
            'violencia', 'muerte', 'muerto', 'guerra', 'ataque',
            'reducción', 'caída', 'descenso', 'disminución', 'recorte',
            'condena', 'ilegal', 'corrupción', 'fraude', 'deuda',
            'desastre', 'colapso', 'quiebra', 'liquidación', 'insolvencia',
            'protesta', 'manifestación', 'huelga', 'ruptura', 'superpoblación',
            'preocupación', 'denuncia', 'acusación', 'falta', 'ausencia'
        }

        # Palabras intensificadoras
        self.intensificadores = {
            'muy', 'extremadamente', 'totalmente', 'completamente',
            'gravemente', 'fuertemente', 'altamente'
        }

        # Palabras negadoras (invierten el sentimiento)
        self.negadores = {
            'no', 'sin', 'nunca', 'jamás', 'tampoco', 'ningún', 'ninguna'
        }

    def limpiar_texto(self, texto):
        """Limpia y normaliza el texto"""
        if pd.isna(texto):
            return []
        texto = str(texto).lower()
        # Eliminar puntuación pero mantener palabras
        texto = re.sub(r'[^\w\s]', ' ', texto)
        palabras = texto.split()
        return palabras

    def analizar_sentimiento(self, palabras):
        """Analiza el sentimiento basado en palabras clave"""
        score_positivo = 0
        score_negativo = 0

        for i, palabra in enumerate(palabras):
            # Factor de intensificación
            factor = 1.0

            # Verificar si la palabra anterior es intensificador
            if i > 0 and palabras[i-1] in self.intensificadores:
                factor = 1.5

            # Verificar si hay negación cerca
            negacion = False
            if i > 0 and palabras[i-1] in self.negadores:
                negacion = True
            if i > 1 and palabras[i-2] in self.negadores:
                negacion = True

            # Contar palabras positivas
            if palabra in self.palabras_positivas:
                if negacion:
                    score_negativo += factor
                else:
                    score_positivo += factor

            # Contar palabras negativas
            if palabra in self.palabras_negativas:
                if negacion:
                    score_positivo += factor
                else:
                    score_negativo += factor

        return score_positivo, score_negativo

    def clasificar_noticia(self, titulo, cuerpo):
        """Clasifica una noticia completa"""
        # Procesar título (darle más peso)
        palabras_titulo = self.limpiar_texto(titulo)
        pos_titulo, neg_titulo = self.analizar_sentimiento(palabras_titulo)

        # Procesar cuerpo
        palabras_cuerpo = self.limpiar_texto(cuerpo)
        pos_cuerpo, neg_cuerpo = self.analizar_sentimiento(palabras_cuerpo)

        # Título tiene peso 2x
        total_positivo = (pos_titulo * 2) + pos_cuerpo
        total_negativo = (neg_titulo * 2) + neg_cuerpo

        # Calcular balance
        balance = total_positivo - total_negativo
        total_palabras = len(palabras_titulo) + len(palabras_cuerpo)

        # Normalizar por longitud del texto
        if total_palabras > 0:
            balance_normalizado = balance / (total_palabras / 100)
        else:
            balance_normalizado = 0

        # Clasificar
        if balance_normalizado < -UMBRAL_ORIGINAL:
            tono = "negativa"
        elif balance_normalizado > UMBRAL_ORIGINAL:
            tono = "positiva"
        else:
            tono = "neutra"

        return tono, balance_normalizado


def calcular_balances(df):
    """Balance normalizado del léxico para cada fila de un DataFrame con Título y Cuerpo."""
    analizador = AnalizadorLexicon()
    return np.array([analizador.clasificar_noticia(t, c)[1]
                     for t, c in zip(df["Título"], df["Cuerpo"])])
