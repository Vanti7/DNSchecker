"""
Module de vérification DNS
"""

import queue
import threading
from typing import Any, Dict, List, Tuple

import dns.resolver

try:
    from .config import DNS_CONFIG, DNS_SERVERS
except ImportError:
    from config import DNS_CONFIG, DNS_SERVERS


class DNSChecker:
    """Classe pour effectuer les vérifications DNS"""

    def __init__(self, dns_servers: List[Tuple[str, str]] = None):
        """
        Initialise le vérificateur DNS

        Args:
            dns_servers: Liste des serveurs DNS à utiliser (IP, nom)
        """
        self.dns_servers = dns_servers or DNS_SERVERS
        self.is_checking = False
        self.result_queue = queue.Queue()

    def query_dns(self, domain: str, record_type: str, dns_server: str) -> List[str]:
        """
        Interroge un serveur DNS pour un domaine et type d'enregistrement

        Args:
            domain: Le domaine à vérifier
            record_type: Le type d'enregistrement (A, AAAA, CNAME, etc.)
            dns_server: L'adresse IP du serveur DNS

        Returns:
            Liste des valeurs retournées par le serveur DNS
        """
        resolver = dns.resolver.Resolver()
        resolver.nameservers = [dns_server]
        resolver.timeout = DNS_CONFIG["timeout"]
        resolver.lifetime = DNS_CONFIG["lifetime"]

        try:
            answers = resolver.resolve(domain, record_type)
            return [str(rdata) for rdata in answers]
        except dns.resolver.NXDOMAIN:
            return ["NXDOMAIN"]
        except dns.resolver.NoAnswer:
            return ["NO_ANSWER"]
        except dns.resolver.Timeout:
            return ["TIMEOUT"]
        except Exception as e:
            return [f"ERROR: {str(e)[:50]}"]

    def check_single_record(
        self, domain: str, record_type: str, expected_value: str = None
    ) -> Dict[str, Any]:
        """
        Vérifie un seul enregistrement DNS sur tous les serveurs

        Args:
            domain: Le domaine à vérifier
            record_type: Le type d'enregistrement
            expected_value: La valeur attendue (optionnel)

        Returns:
            Dictionnaire avec les résultats de la vérification
        """
        results = {}
        propagated_count = 0

        for dns_ip, dns_name in self.dns_servers:
            if not self.is_checking:
                break

            values = self.query_dns(domain, record_type, dns_ip)
            results[dns_name] = {"values": values, "propagated": False}

            if expected_value:
                if any(expected_value.lower() in v.lower() for v in values):
                    results[dns_name]["propagated"] = True
                    propagated_count += 1

        propagation_percent = (
            (propagated_count / len(self.dns_servers)) * 100 if expected_value else 0
        )

        return {
            "domain": domain,
            "record_type": record_type,
            "expected_value": expected_value,
            "results": results,
            "propagation_percent": propagation_percent,
            "fully_propagated": propagation_percent == 100,
        }

    def check_records_batch(
        self, records: List[Dict[str, str]], progress_callback=None
    ) -> List[Dict[str, Any]]:
        """
        Vérifie une liste d'enregistrements DNS

        Args:
            records: Liste des enregistrements à vérifier
            progress_callback: Fonction de callback pour les mises à jour de progression

        Returns:
            Liste des résultats de vérification
        """
        results = []
        total = len(records)

        for idx, record in enumerate(records):
            if not self.is_checking:
                break

            domain = record.get("domain", "").strip()
            record_type = record.get("type", "").strip().upper()
            expected_value = (
                record.get("value", "").strip() if record.get("value") else None
            )

            if not domain or not record_type:
                continue

            # Callback de progression
            if progress_callback:
                progress_callback(
                    "progress",
                    {
                        "current": idx + 1,
                        "total": total,
                        "domain": domain,
                        "record_type": record_type,
                    },
                )

            result = self.check_single_record(domain, record_type, expected_value)
            results.append(result)

            # Callback de résultat
            if progress_callback:
                progress_callback("result", result)

        return results

    def start_check(self):
        """Démarre la vérification"""
        self.is_checking = True

    def stop_check(self):
        """Arrête la vérification"""
        self.is_checking = False

    def check_records_threaded(
        self, records: List[Dict[str, str]], progress_callback=None
    ):
        """
        Lance la vérification dans un thread séparé

        Args:
            records: Liste des enregistrements à vérifier
            progress_callback: Fonction de callback pour les mises à jour
        """

        def worker():
            self.start_check()
            results = self.check_records_batch(records, progress_callback)

            # Callback de fin
            if progress_callback:
                progress_callback(
                    "completed",
                    {
                        "results": results,
                        "total_checked": len(results),
                        "fully_propagated": sum(
                            1 for r in results if r["fully_propagated"]
                        ),
                    },
                )

        thread = threading.Thread(target=worker)
        thread.daemon = True
        thread.start()
        return thread
