"""
Tests pour le module de filtrage DNS
"""

import sys
import os

# Ajouter le répertoire src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from dns_filter import DNSFilter


def test_filter_by_record_type():
    """Test du filtrage par type d'enregistrement"""
    results = [
        {"domain": "example.com", "record_type": "A", "results": {}},
        {"domain": "example.com", "record_type": "TXT", "results": {}},
        {"domain": "example.com", "record_type": "MX", "results": {}},
    ]

    # Filtrer uniquement les TXT
    filtered = DNSFilter.filter_by_record_type(results, ["TXT"])
    assert len(filtered) == 1
    assert filtered[0]["record_type"] == "TXT"

    # Filtrer A et MX
    filtered = DNSFilter.filter_by_record_type(results, ["A", "MX"])
    assert len(filtered) == 2

    # Sans filtre, retourner tous les résultats
    filtered = DNSFilter.filter_by_record_type(results, [])
    assert len(filtered) == 3


def test_filter_by_content():
    """Test du filtrage par contenu"""
    results = [
        {
            "domain": "example.com",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=spf1 include:_spf.google.com ~all"]},
            },
        },
        {
            "domain": "example.org",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=DMARC1; p=none"]},
            },
        },
        {
            "domain": "example.net",
            "record_type": "A",
            "results": {
                "Google": {"values": ["192.168.1.1"]},
            },
        },
    ]

    # Filtrer les SPF
    filtered = DNSFilter.filter_by_content(results, "v=spf1")
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.com"

    # Filtrer DMARC (insensible à la casse par défaut)
    filtered = DNSFilter.filter_by_content(results, "dmarc")
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.org"

    # Sans filtre
    filtered = DNSFilter.filter_by_content(results, "")
    assert len(filtered) == 3


def test_filter_spf_records():
    """Test du filtre SPF prédéfini"""
    results = [
        {
            "domain": "example.com",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=spf1 include:_spf.google.com ~all"]},
            },
        },
        {
            "domain": "example.org",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=DMARC1; p=none"]},
            },
        },
        {
            "domain": "example.net",
            "record_type": "A",
            "results": {
                "Google": {"values": ["192.168.1.1"]},
            },
        },
    ]

    filtered = DNSFilter.filter_spf_records(results)
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.com"


def test_filter_dmarc_records():
    """Test du filtre DMARC prédéfini"""
    results = [
        {
            "domain": "example.com",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=spf1 include:_spf.google.com ~all"]},
            },
        },
        {
            "domain": "example.org",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=DMARC1; p=none"]},
            },
        },
    ]

    filtered = DNSFilter.filter_dmarc_records(results)
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.org"


def test_apply_filters():
    """Test de l'application de filtres multiples"""
    results = [
        {
            "domain": "example.com",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=spf1 include:_spf.google.com ~all"]},
            },
        },
        {
            "domain": "example.org",
            "record_type": "TXT",
            "results": {
                "Google": {"values": ["v=DMARC1; p=none"]},
            },
        },
        {
            "domain": "example.net",
            "record_type": "A",
            "results": {
                "Google": {"values": ["192.168.1.1"]},
            },
        },
    ]

    # Filtre prédéfini SPF
    filtered = DNSFilter.apply_filters(results, preset_filter="spf")
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.com"

    # Filtre par type uniquement
    filtered = DNSFilter.apply_filters(results, record_types=["TXT"])
    assert len(filtered) == 2

    # Filtre par contenu
    filtered = DNSFilter.apply_filters(results, content_filter="192.168")
    assert len(filtered) == 1
    assert filtered[0]["domain"] == "example.net"


def test_get_available_record_types():
    """Test de la récupération des types d'enregistrements disponibles"""
    results = [
        {"domain": "example.com", "record_type": "A", "results": {}},
        {"domain": "example.com", "record_type": "TXT", "results": {}},
        {"domain": "example.com", "record_type": "MX", "results": {}},
        {"domain": "example.org", "record_type": "A", "results": {}},
    ]

    types = DNSFilter.get_available_record_types(results)
    assert len(types) == 3
    assert "A" in types
    assert "TXT" in types
    assert "MX" in types


if __name__ == "__main__":
    print("Exécution des tests de filtrage DNS...")

    test_filter_by_record_type()
    print("✅ test_filter_by_record_type passé")

    test_filter_by_content()
    print("✅ test_filter_by_content passé")

    test_filter_spf_records()
    print("✅ test_filter_spf_records passé")

    test_filter_dmarc_records()
    print("✅ test_filter_dmarc_records passé")

    test_apply_filters()
    print("✅ test_apply_filters passé")

    test_get_available_record_types()
    print("✅ test_get_available_record_types passé")

    print("\n🎉 Tous les tests sont passés avec succès !")

