"""
Migrate all celebrity knowledge bases to vector stores
"""

import os
from .vector_store import migrate_pickle_to_vector

def migrate_all_celebrities():
    """Migrate all celebrity pickle files to ChromaDB"""

    celebrities = [
        {
            "name": "lenny_rachitsky",
            "pickle": "data/rag_db/lenny_rachitsky.pkl"
        },
        {
            "name": "paul_graham",
            "pickle": "data/rag_db/paul_graham.pkl"
        },
        {
            "name": "naval_ravikant",
            "pickle": "data/rag_db/naval_ravikant.pkl"
        }
    ]

    print("🚀 Starting migration of all celebrity knowledge bases...\n")

    results = {}

    for celeb in celebrities:
        print(f"\n{'='*60}")
        print(f"Migrating: {celeb['name']}")
        print(f"{'='*60}")

        try:
            vector_rag = migrate_pickle_to_vector(
                pickle_path=celeb['pickle'],
                collection_name=celeb['name'],
                clear_existing=True
            )

            stats = vector_rag.get_stats()
            results[celeb['name']] = {
                'status': 'success',
                'chunks': stats['total_chunks']
            }

        except Exception as e:
            print(f"❌ Error migrating {celeb['name']}: {e}")
            results[celeb['name']] = {
                'status': 'error',
                'error': str(e)
            }

    # Summary
    print(f"\n\n{'='*60}")
    print("📊 MIGRATION SUMMARY")
    print(f"{'='*60}")

    for name, result in results.items():
        if result['status'] == 'success':
            print(f"✅ {name:20} - {result['chunks']} chunks migrated")
        else:
            print(f"❌ {name:20} - Error: {result['error']}")

    print("\n✨ Migration complete!\n")


if __name__ == "__main__":
    migrate_all_celebrities()
