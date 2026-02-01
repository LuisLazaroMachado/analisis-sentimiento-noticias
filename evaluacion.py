"""
Análisis de Sentimiento de Noticias - Versión Ligera (Basada en Léxico)
Autor: [Tu nombre]
Nota: Desarrollado con asistencia de Claude (Anthropic)

Alternativa más rápida usando diccionarios de palabras positivas/negativas
"""

import pandas as pd
import re
from collections import Counter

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
        if balance_normalizado < -0.5:
            tono = "negativa"
        elif balance_normalizado > 0.5:
            tono = "positiva"
        else:
            tono = "neutra"
        
        return tono, balance_normalizado
    
    def calcular_valor_numerico(self, tono, balance):
        """Convierte a escala -10 a +10"""
        # Escalar el balance a la escala -10 a +10
        # Balance típico está entre -5 y +5
        if tono == "negativa":
            # Mapear balance negativo a rango -10 a -4
            valor = max(-10, min(-4, balance * 2 - 4))
        elif tono == "positiva":
            # Mapear balance positivo a rango +4 a +10
            valor = max(4, min(10, balance * 2 + 4))
        else:
            # Neutra: -3.99 a +3.99
            valor = max(-3.99, min(3.99, balance * 2))
        
        return round(valor, 2)


def procesar_con_lexicon(archivo_entrada, archivo_salida):
    """Procesa noticias usando análisis léxico"""
    print(f"Leyendo archivo: {archivo_entrada}")
    df = pd.read_excel(archivo_entrada)
    
    print(f"Total de noticias: {len(df)}")
    
    analizador = AnalizadorLexicon()
    
    resultados = []
    
    for idx, row in df.iterrows():
        print(f"Procesando {idx + 1}/{len(df)}...")
        
        titulo = row.get('Título', '')
        cuerpo = row.get('Cuerpo', '')
        
        tono, balance = analizador.clasificar_noticia(titulo, cuerpo)
        valor = analizador.calcular_valor_numerico(tono, balance)
        
        resultados.append({
            'NoticiaID': row.get('NoticiaID', ''),
            'Medio': row.get('Medio', ''),
            'Tipo de Medio': row.get('Tipo de Medio', ''),
            'País': row.get('País', ''),
            'Título': titulo,
            'Cuerpo': cuerpo,
            'Tono': tono,
            'Valor_Numerico': valor
        })
    
    # Crear DataFrame con resultados
    df_resultado = pd.DataFrame(resultados)
    
    # Guardar
    print(f"\nGuardando en: {archivo_salida}")
    df_resultado.to_excel(archivo_salida, index=False)
    
    # Estadísticas
    print("\n=== ESTADÍSTICAS ===")
    print(df_resultado['Tono'].value_counts())
    print(f"\nValor promedio: {df_resultado['Valor_Numerico'].mean():.2f}")
    print(f"Min: {df_resultado['Valor_Numerico'].min():.2f}")
    print(f"Max: {df_resultado['Valor_Numerico'].max():.2f}")
    
    return df_resultado


if __name__ == "__main__":
    archivo_entrada = "noticias_sin_tono.xlsx"
    archivo_salida = "noticias_con_tono_lexicon.xlsx"
    
    resultados = procesar_con_lexicon(archivo_entrada, archivo_salida)
    print("\n¡Completado!")