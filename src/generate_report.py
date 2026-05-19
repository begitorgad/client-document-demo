import argparse
import json
from pathlib import Path

import ollama

from extract_text import extract_text


MODEL_NAME = "mistral"

def load_prompt(client_name: str, document_text: str) -> str:
    with open("prompts/report_prompt.txt", "r", encoding="utf-8") as file:
        template = file.read()

    return template.format(
        client_name=client_name,
        document_text=document_text,
    )

def generate_client_report(document_text: str, client_name: str) -> str:
    prompt = load_prompt(client_name, document_text)

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    content = response["message"]["content"]

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        raise ValueError("Le modèle n'a pas retourné un JSON valide.")

def format_report(data: dict) -> str:
    report = "RAPPORT D'ANALYSE DOCUMENTAIRE\n\n"

    report += "Résumé :\n"
    report += f"{data['resume']}\n\n"

    report += "Informations importantes :\n"
    for item in data["informations_importantes"]:
        report += f"- {item}\n"

    report += "\nBesoins identifiés :\n"
    for item in data["besoins_identifies"]:
        report += f"- {item}\n"

    report += "\nRecommandations :\n"
    for item in data["recommandations"]:
        report += f"- {item}\n"

    report += "\nConclusion :\n"
    report += f"{data['conclusion']}\n"

    return report

def save_report(report: str, client_name: str) -> Path:
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    file_name = f"rapport_{client_name.lower().replace(' ', '_')}.txt"
    output_path = reports_dir / file_name

    output_path.write_text(report, encoding="utf-8")

    return output_path

def main():
    parser = argparse.ArgumentParser(
        description="Génère un rapport client à partir d'un document."
    )
    parser.add_argument("document", help="Chemin du document à analyser")
    parser.add_argument("--client", required=True, help="Nom du client")

    args = parser.parse_args()

    document_text = extract_text(args.document)
    report_data = generate_client_report(
        document_text,
        args.client,
    )

    formatted_report = format_report(report_data)

    output_path = save_report(
        formatted_report,
        args.client,
    )

    print("Rapport généré avec succès.")
    print(f"Fichier créé : {output_path}")


if __name__ == "__main__":
    main()
