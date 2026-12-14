# WUDA — Automatyzacja i wdrażanie aplikacji webowej

Projekt pokazuje, jak przygotować, przetestować i uruchomić aplikację internetową w sposób powtarzalny i bezpieczny. Jako przykład służy prosta aplikacja ankietowa napisana w technologii Django, natomiast głównym celem pracy jest zbudowanie wokół niej kompletnego procesu wdrażania.

Szczegółowa instrukcja techniczna dla osób chcących uruchomić projekt na własnym komputerze lub serwerze znajduje się w pliku [SETUP.md](./SETUP.md).

## 1. Po co to wszystko?

Jednym z najczęstszych problemów w tworzeniu oprogramowania jest sytuacja, w której program działa bez zarzutu na komputerze autora, ale przestaje działać po przeniesieniu na docelowy serwer. Wynika to zwykle z różnic w wersjach systemu, brakujących bibliotek albo ręcznych błędów przy konfiguracji. Podobnie wygląda kwestia aktualizacji — ręczne wgrywanie zmian na serwer łatwo prowadzi do awarii.

W tym projekcie rozwiązaliśmy te problemy w trzech krokach:

1. **Zamknięcie aplikacji w gotowej paczce.** Zamiast ręcznie instalować wymagane narzędzia na serwerze, pakujemy aplikację wraz z całym jej otoczeniem w jeden kontener Docker. Dzięki temu działa ona dokładnie tak samo na każdym komputerze.
2. **Automatyczna kontrola jakości.** Każda proponowana zmiana w kodzie jest automatycznie sprawdzana przez zestaw testów i narzędzi weryfikujących poprawność zapisu. Dopiero gdy wszystkie testy przejdą pomyślnie, system sam buduje nową wersję aplikacji.
3. **Zarządzanie na klastrze serwerów.** Aplikację oraz jej bazę danych uruchamiamy w środowisku Kubernetes za pomocą szablonu Helm. System sam pilnuje, czy aplikacja odpowiada, aktualizuje strukturę bazy danych przed uruchomieniem i potrafi automatycznie przywrócić działanie w razie usterki.

## 2. Jak to działa w praktyce

Poniższy schemat pokazuje całą drogę kodu — od momentu wprowadzenia zmiany przez programistę aż po udostępnienie działającej strony użytkownikowi.

```mermaid
flowchart LR
    subgraph CI["Automatyczna kontrola i budowanie — GitHub Actions"]
        A["Zmiana w kodzie"] --> B["Testy automatyczne i kontrola jakości"]
        B -->|"po zatwierdzeniu"| C["Zbudowanie gotowej paczki"]
        C --> D[("Rejestr obrazów GHCR")]
    end

    subgraph K8S["Środowisko uruchomieniowe — Kubernetes i Helm"]
        U["Użytkownik"] --> I["Brama sieciowa Traefik"]
        I --> S["Usługa kierująca ruch"]
        S --> P["Aplikacja WUDA"]
        INIT["Sprawdzenie bazy i migracje"] -.->|"przed startem"| P
        P <--> DB[("Baza PostgreSQL lub baza zewnętrzna")]
        CFG["Konfiguracja i hasła"] -.-> P
        CFG -.-> DB
    end

    D -.->|"pobranie nowej wersji"| P
```

## 3. Co zostało zrobione

### Etap 1: Pakowanie aplikacji i automatyzacja

* **Powtarzalne środowisko.** Aplikacja korzysta z języka Python 3.14 oraz narzędzia `uv`, które pilnuje spójności wszystkich używanych bibliotek. Zamiast wbudowanego serwera testowego uruchomiliśmy serwer produkcyjny Gunicorn oraz obsługę plików statycznych przez WhiteNoise.
* **Bezpieczeństwo kontenera.** Program wewnątrz kontenera nie działa z pełnymi uprawnieniami administratora, lecz jako osobny użytkownik systemowy o ograniczonych prawach. W razie ewentualnego błędu bezpieczeństwa ogranicza to pole manewru wewnątrz systemu.
* **Spójne uruchamianie lokalne.** Za pomocą `docker-compose` można jednym poleceniem uruchomić całą aplikację razem z bazą danych PostgreSQL 17. Aktualizacja struktury bazy danych odbywa się w osobnym, kontrolowanym kroku przed startem samej strony.
* **Automatyczny potok w GitHub Actions.** Każda propozycja zmiany kodu uruchamia testy jednostkowe na prawdziwej bazie danych, sprawdzenie stylu kodu oraz walidację szablonu wdrożeniowego. Gotowa paczka trafia do rejestru obrazów dopiero po zatwierdzeniu i scaleniu zmian z główną gałęzią projektu.

### Etap 2: Wdrożenie na klaster Kubernetes

Stworzyliśmy własny szablon wdrożeniowy Helm w katalogu `charts/wuda`, który pozwala jednym poleceniem uruchomić cały system na klastrze K3s. Najważniejsze rozwiązania z tego etapu to:

* **Oddzielenie konfiguracji od kodu.** Ustawienia aplikacji są przekazywane z zewnątrz przez obiekt `ConfigMap`, więc zmianę parametrów można wprowadzić bez przebudowywania aplikacji. Zmiana konfiguracji automatycznie wymusza bezpieczny restart uruchomionych instancji.
* **Bezpieczne przechowywanie haseł.** W repozytorium nie ma żadnych prawdziwych haseł ani kluczy szyfrujących. Szablon obsługuje opcję `existingSecret`, która pozwala podpiąć dane dostępowe utworzone wcześniej bezpośrednio na klastrze.
* **Wybór bazy danych.** Domyślnie szablon uruchamia bazę PostgreSQL 17 bezpośrednio na klastrze i zapisuje jej dane na trwałym dysku, aby nie zniknęły po restarcie. Jednym przełącznikiem można jednak wyłączyć lokalną bazę i podpiąć aplikację do zewnętrznego serwera bazodanowego.
* **Stabilność i kontrola zasobów.** Aplikacja ma określone limity pamięci i procesora, dzięki czemu pojedynczy błąd nie przeciąży całego serwera. System regularnie sprawdza, czy aplikacja odpowiada na żądania, a przed jej uruchomieniem automatycznie czeka na gotowość bazy i wykonuje migracje.

### Etap 3: Monitoring i obserwowalność

Etap w przygotowaniu. W kolejnym kroku system zostanie rozbudowany o zbieranie metryk wydajnościowych oraz centralne logowanie z użyciem narzędzi Prometheus, Grafana i OpenTelemetry.