

import re
import csv
import os

def parse_twr_log(input_file, output_file):
    
    
    # Vérifier que le fichier existe
    if not os.path.exists(input_file):
        print(f" Erreur : Le fichier '{input_file}' n'existe pas !")
        print(f"   Vérifiez le chemin et le nom du fichier.")
        return
    
    # Pattern 1: Format avec espaces multiples "-> 394    1.85    436    2.04"
    result_pattern1 = re.compile(
        r'(\d+\.\d+)\s+dwm1001-\d+\s+->\s+(\d+)\s+(\d+\.\d+)\s+(\d+)\s+(\d+\.\d+)'
    )
    
    # Pattern 2: Format avec tabulations
    result_pattern2 = re.compile(
        r'(\d+\.\d+)\s+dwm1001-\d+\s+->\t(\d+)\t(\d+\.\d+)\t(\d+)\t(\d+\.\d+)'
    )
    
    # Pattern 3: Format plus simple (sans les espaces fixes)
    result_pattern3 = re.compile(
        r'(\d+\.\d+).*?->\s*(\d+)\s+(\d+\.?\d*)\s+(\d+)\s+(\d+\.?\d*)'
    )
    
    # Pattern pour New TWR
    new_twr_pattern = re.compile(r'(\d+\.\d+)\s+dwm1001-\d+\s+->\s+New TWR')
    
    results = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f" Fichier lu : {len(lines)} lignes")
    
    # Afficher les 5 premières lignes pour debug
    print("\n🔍 Aperçu des 5 premières lignes du fichier :")
    for i, line in enumerate(lines[:5]):
        print(f"   Ligne {i+1}: {repr(line[:80])}")
    print()
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        
        # Essayer les différents patterns
        match = result_pattern1.search(line)
        if not match:
            match = result_pattern2.search(line)
        if not match:
            match = result_pattern3.search(line)
        
        if match:
            timestamp = float(match.group(1))
            tof_raw = int(match.group(2))
            dist_raw = float(match.group(3))
            tof_corr = int(match.group(4))
            dist_corr = float(match.group(5))
            
            t4 = timestamp
            
            # Chercher New TWR avant
            t1 = None
            j = i - 1
            while j >= 0 and j > i - 10:
                prev_line = lines[j].strip()
                new_match = new_twr_pattern.search(prev_line)
                if new_match:
                    t1 = float(new_match.group(1))
                    break
                j -= 1
            
            if t1 is None:
                t1 = timestamp - 0.5
            
            results.append({
                't1': t1,
                't4': t4,
                'tof_raw': tof_raw,
                'distance_raw': dist_raw,
                'tof_corrected': tof_corr,
                'distance_corrected': dist_corr
            })
            
            print(f" Ligne {i+1}: t4={timestamp}, dist={dist_raw}m")
        
        i += 1
    
    if not results:
        print("\n Aucune ligne de résultat trouvée !")
        print("   Assurez-vous que votre fichier contient des lignes comme :")
        print("   1778852299.4940524 dwm1001-29 -> 394    1.85    436    2.04")
        return
    
    # Écriture du CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['t1', 't4', 'tof_raw', 'distance_raw', 'tof_corrected', 'distance_corrected']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=',')
        
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    
    print(f"\n✅ Conversion terminée : {len(results)} rangings traités")
    print(f"📁 Fichier généré : {output_file}")
    
    # Afficher un aperçu
    print("\n📊 Aperçu des 5 premières lignes du CSV :")
    for row in results[:5]:
        print(f"  {row['t1']:.2f},{row['t4']:.2f},{row['tof_raw']},{row['distance_raw']:.3f},{row['tof_corrected']},{row['distance_corrected']:.3f}")

if __name__ == "__main__":
    # Configuration
    INPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\base de données TWR\Mesures_TWR_UWB.csv"
    OUTPUT_FILE = r"C:\Users\anasd\OneDrive\Bureau\base de données TWR\Mesures_TWR_UWB_final.csv"
    
    # Exécution
    parse_twr_log(INPUT_FILE, OUTPUT_FILE)