# ...existing code...
from typing import List, Optional
import requests
import json
from pydantic import BaseModel, ValidationError, Field

SAX_URL = "http://localhost:8888/generate"

def clean_json_string(s: str) -> str:
    """Heurística para extrair JSON válido de ruído do LLM"""
    s = s.replace("```json", "").replace("```", "")
    start = s.find('{')
    end = s.rfind('}')
    if start != -1 and end != -1:
        return s[start:end+1]
    return s

class Suspeito(BaseModel):
    descricao: Optional[str] = Field(None, description="roupa, características físicas")
    veiculo: Optional[str] = Field(None, description="tipo, cor, placa")


class Ocorrencia(BaseModel):
    tipo_ocorrencia: Optional[str] = Field(None, description="ex.: Roubo, Agressão, Acidente")
    localizacao: Optional[str] = Field(None, description="endereço ou ponto de referência")
    suspeitos: List[Suspeito] = Field(default_factory=list)
    armas: Optional[str] = Field(None, description="ex.: arma de fogo, faca, nenhuma")

example_input = "TRANSCRIÇÃO: Socorro, tem um homem armado na Rua da Consolação, perto do metrô. Ele está de camisa vermelha. O veículo é um fusca."

example_obj = Ocorrencia(
    tipo_ocorrencia="Pessoa Armada",
    localizacao="Rua da Consolação, perto do metrô",
    suspeitos=[Suspeito(descricao="camisa vermelha", veiculo="fusca")],
    armas="arma de fogo"
)

def make_structured(pydantic_model, example_in, example_out, base_prompt, task_input):
    schema_name = pydantic_model.__name__
    schema_json = pydantic_model.model_json_schema()
    schema_dict_str = json.dumps(schema_json, ensure_ascii=False, indent=4)

    system_instruction = f"""
    Você é um sistema especialista em extração de entidades.
    Extraia entidades da transcrição usando o schema '{schema_name}' definido a seguir.

    Schema {schema_name}:
    {schema_dict_str}

    Retorne APENAS um objeto JSON válido que corresponda ao schema {schema_name}.
    """

    example_output = json.dumps(example_out.model_dump(mode='json'), ensure_ascii=False)

    full_prompt = f"""
    {system_instruction}

    {base_prompt}

    Exemplo:
    Entrada: {example_in}
    Saída: {example_output}

    Tarefa:
    Entrada: {task_input}
    Saída: {{"""

    return full_prompt

def query_sax_json(transcript_text: str) -> Optional[Ocorrencia]:
    tarefa_especifica = """
        Você é um sistema especialista em extração de entidades para chamadas de emergência (190).
        Após terminar de escrever o JSON (último }), cale-se e não escreva mais nada (sem lembretes).
    """
    prompt = make_structured(
        pydantic_model=Ocorrencia,
        example_in=example_input,
        example_out=example_obj,
        base_prompt=tarefa_especifica,
        task_input=transcript_text
    )
    
    print("Full Prompt:", prompt)
    payload = {
        "model": "/sax/test/gemma7bfp16",
        "query": prompt,
        "extra_parameters": {
            "temperature": 0.01
        }
    }

    try:
        response = requests.post(SAX_URL, json=payload)
        response.raise_for_status()

        # Saxml retorna texto bruto. Como terminamos o prompt com "{",
        # o modelo retornará o RESTO do JSON.
        raw_completion = response.json()[0][0]
        full_json_str = "{" + raw_completion
        print('full_json_str:', full_json_str)

        # Limpeza (Pós-processamento)
        full_json_str = clean_json_string(full_json_str)
        print('post processed:', full_json_str)

        parsed = json.loads(full_json_str)
        print("Parsed JSON:", parsed)

        # Validação/parse com pydantic
        ocorrencia = Ocorrencia.model_validate(parsed)  # Apenas para validação explícita
        #ocorrencia = Ocorrencia.parse_obj(parsed)
        return ocorrencia

    except ValidationError as ve:
        print("Validação falhou:", ve)
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

# --- TEST ---
if __name__ == "__main__":
    transcript = "Emergência, roubo em andamento. Dois indivíduos numa moto preta na Avenida Paulista, 900. Um deles está armado."
    result = query_sax_json(transcript)

    if result is not None:
        # imprime JSON validado/normalizado pelo pydantic
        print(result.model_dump(mode='json'))
    else:
        print("Nenhuma ocorrência retornada ou validação falhou.")