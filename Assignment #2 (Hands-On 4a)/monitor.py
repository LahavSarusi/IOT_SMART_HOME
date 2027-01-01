# Continuous subscribe session: shows every event of the cubes set
from cubes import Cubes, run_forever

if __name__ == "__main__":
    run_forever(Cubes())
