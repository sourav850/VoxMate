def handle_general_chat(payload: dict) -> None:
    answer = str(payload.get("response") or "(Empty)")
    print("\n--- Assistant ---------------------------------------------------")
    print(answer)
    print("-----------------------------------------------------------------\n")