"""
Module de filtrage des résultats DNS
"""

from typing import Any, Dict, List, Optional


class DNSFilter:
    """Classe pour filtrer les résultats DNS"""

    @staticmethod
    def filter_by_record_type(
        results: List[Dict[str, Any]], record_types: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Filtre les résultats par type d'enregistrement

        Args:
            results: Liste des résultats DNS
            record_types: Liste des types d'enregistrements à garder (ex: ['TXT', 'A'])

        Returns:
            Liste filtrée des résultats
        """
        if not record_types:
            return results

        record_types_upper = [rt.upper() for rt in record_types]
        return [
            result
            for result in results
            if result.get("record_type", "").upper() in record_types_upper
        ]

    @staticmethod
    def filter_by_content(
        results: List[Dict[str, Any]], search_term: str, case_sensitive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Filtre les résultats par contenu dans les valeurs DNS

        Args:
            results: Liste des résultats DNS
            search_term: Terme à rechercher dans les valeurs
            case_sensitive: Si True, la recherche est sensible à la casse

        Returns:
            Liste filtrée des résultats
        """
        if not search_term:
            return results

        filtered_results = []

        for result in results:
            dns_results = result.get("results", {})
            has_match = False

            for dns_name, dns_data in dns_results.items():
                values = dns_data.get("values", [])

                for value in values:
                    if case_sensitive:
                        if search_term in value:
                            has_match = True
                            break
                    else:
                        if search_term.lower() in value.lower():
                            has_match = True
                            break

                if has_match:
                    break

            if has_match:
                filtered_results.append(result)

        return filtered_results

    @staticmethod
    def filter_spf_records(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filtre pour ne garder que les enregistrements TXT contenant des SPF

        Args:
            results: Liste des résultats DNS

        Returns:
            Liste filtrée des résultats contenant uniquement les SPF
        """
        # D'abord filtrer par type TXT
        txt_results = DNSFilter.filter_by_record_type(results, ["TXT"])

        # Ensuite filtrer par contenu SPF
        return DNSFilter.filter_by_content(txt_results, "v=spf1", case_sensitive=False)

    @staticmethod
    def filter_dmarc_records(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filtre pour ne garder que les enregistrements TXT contenant des DMARC

        Args:
            results: Liste des résultats DNS

        Returns:
            Liste filtrée des résultats contenant uniquement les DMARC
        """
        txt_results = DNSFilter.filter_by_record_type(results, ["TXT"])
        return DNSFilter.filter_by_content(txt_results, "v=DMARC1", case_sensitive=False)

    @staticmethod
    def filter_dkim_records(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filtre pour ne garder que les enregistrements TXT contenant des DKIM

        Args:
            results: Liste des résultats DNS

        Returns:
            Liste filtrée des résultats contenant uniquement les DKIM
        """
        txt_results = DNSFilter.filter_by_record_type(results, ["TXT"])
        return DNSFilter.filter_by_content(txt_results, "v=DKIM1", case_sensitive=False)

    @staticmethod
    def apply_filters(
        results: List[Dict[str, Any]],
        record_types: Optional[List[str]] = None,
        content_filter: Optional[str] = None,
        preset_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Applique plusieurs filtres sur les résultats

        Args:
            results: Liste des résultats DNS
            record_types: Liste des types d'enregistrements à garder
            content_filter: Terme à rechercher dans les valeurs
            preset_filter: Filtre prédéfini ('spf', 'dmarc', 'dkim')

        Returns:
            Liste filtrée des résultats
        """
        filtered = results

        # Appliquer le filtre prédéfini en premier
        if preset_filter:
            preset_filter_lower = preset_filter.lower()
            if preset_filter_lower == "spf":
                filtered = DNSFilter.filter_spf_records(filtered)
            elif preset_filter_lower == "dmarc":
                filtered = DNSFilter.filter_dmarc_records(filtered)
            elif preset_filter_lower == "dkim":
                filtered = DNSFilter.filter_dkim_records(filtered)

        # Appliquer le filtre par type d'enregistrement
        if record_types:
            filtered = DNSFilter.filter_by_record_type(filtered, record_types)

        # Appliquer le filtre par contenu
        if content_filter:
            filtered = DNSFilter.filter_by_content(filtered, content_filter)

        return filtered

    @staticmethod
    def get_available_record_types(results: List[Dict[str, Any]]) -> List[str]:
        """
        Récupère tous les types d'enregistrements présents dans les résultats

        Args:
            results: Liste des résultats DNS

        Returns:
            Liste des types d'enregistrements uniques
        """
        record_types = set()
        for result in results:
            record_type = result.get("record_type", "")
            if record_type:
                record_types.add(record_type.upper())

        return sorted(list(record_types))

