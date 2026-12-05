import core
import ext
ext.install()
if __name__ == "__main__":
    try:
        core.LOOP.run_until_complete(core.main())
    except KeyboardInterrupt:
        pass
    finally:
        core.save_now()
