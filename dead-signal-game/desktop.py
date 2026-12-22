"""Standalone launcher with a packaged full-story self-test."""
import json
import os
from pathlib import Path
import sys
import traceback

def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        report = Path(sys.argv[2]).resolve()
        os.environ['SDL_VIDEODRIVER'] = 'dummy'
        os.environ['SDL_AUDIODRIVER'] = 'dummy'
        try:
            import playthrough
            playthrough.main()
            report.write_text(json.dumps({'passed': True}), encoding='utf-8')
        except Exception:
            report.write_text(json.dumps({'passed': False, 'error': traceback.format_exc()}), encoding='utf-8')
            raise
        finally:
            import pygame
            pygame.quit()
        return
    import game
    import voice
    try:
        game._run_standalone()
    finally:
        voice.shutdown()

if __name__ == '__main__':
    main()
