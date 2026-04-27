import logging
from parser import load_groups_uvigo

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_parser():
    file_path = r"C:\uvigoauto.csv"
    logging.info(f"Probando el parser modular con {file_path}")
    groups_db = load_groups_uvigo(file_path)
    
    for count, (gid, group) in enumerate(groups_db.items()):
        if count >= 10: break
        logging.info(f"{gid}: Capacidad={group.capacity}, Horarios={len(group.schedule)}")
        
if __name__ == "__main__":
    test_parser()
