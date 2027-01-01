"""离线奖励实验室：固定规则、内存账本，不读取客户端或真实账户。"""
import sqlite3
import sys
import unittest

ASSETS = ("模拟体力", "模拟勾玉", "模拟魂玉")
TASK = "点亮灯塔"


class Lab:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE tasks (
                name TEXT PRIMARY KEY,
                completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0,1)),
                energy INTEGER NOT NULL CHECK(energy >= 0),
                gems INTEGER NOT NULL CHECK(gems >= 0),
                pearls INTEGER NOT NULL CHECK(pearls >= 0)
            );
            CREATE TABLE receipts (
                task TEXT PRIMARY KEY REFERENCES tasks(name),
                energy INTEGER NOT NULL CHECK(energy >= 0),
                gems INTEGER NOT NULL CHECK(gems >= 0),
                pearls INTEGER NOT NULL CHECK(pearls >= 0)
            );
        """)
        with self.db:
            self.db.execute("INSERT INTO tasks VALUES (?,0,10,5,1)", (TASK,))

    def close(self):
        self.db.close()

    def finish(self):
        with self.db:
            self.db.execute("UPDATE tasks SET completed=1 WHERE name=?", (TASK,))

    def settle(self):
        # 账本中一条记录就是一次入账；余额不另存，避免与流水不一致。
        with self.db:
            cur = self.db.execute("""
                INSERT INTO receipts(task,energy,gems,pearls)
                SELECT name,energy,gems,pearls FROM tasks
                WHERE name=? AND completed=1
                ON CONFLICT(task) DO NOTHING
            """, (TASK,))
            if cur.rowcount == 1:
                return "已入账"
            return "已结算，余额不变" if self.count() else "任务未完成，余额不变"

    def count(self):
        return self.db.execute("SELECT count(*) FROM receipts").fetchone()[0]

    def balance(self):
        return self.db.execute("""
            SELECT coalesce(sum(energy),0), coalesce(sum(gems),0),
                   coalesce(sum(pearls),0) FROM receipts
        """).fetchone()

    def status(self):
        done = self.db.execute("SELECT completed FROM tasks").fetchone()[0]
        state = "已结算" if self.count() else ("可结算" if done else "未完成")
        amounts = "，".join(f"{k}={v}" for k,v in zip(ASSETS, self.balance()))
        return f"{TASK}：{state}｜{amounts}｜流水={self.count()}笔"


def demo():
    lab = Lab()
    try:
        print(lab.status())
        print(lab.settle())
        lab.finish()
        print(lab.status())
        print(lab.settle())
        print(lab.status())
        print(lab.settle())
        print(lab.status())
    finally:
        lab.close()


def play():
    lab = Lab()
    print("离线模拟｜任务：点亮灯塔｜奖励：模拟体力10、模拟勾玉5、模拟魂玉1")
    try:
        while True:
            print(lab.status())
            action = input("1 完成任务  2 结算  3 查流水  4 重置  0 退出 > ").strip()
            if action == "0":
                break
            elif action == "1":
                lab.finish()
            elif action == "2":
                print(lab.settle())
            elif action == "3":
                rows = list(lab.db.execute("SELECT task,energy,gems,pearls FROM receipts"))
                if not rows:
                    print("暂无流水")
                for name,e,g,p in rows:
                    print(f"{name}：模拟体力+{e}，模拟勾玉+{g}，模拟魂玉+{p}")
            elif action == "4":
                lab.close()
                lab = Lab()
            else:
                print("请输入 0 到 4。")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        lab.close()
        print("已退出，内存账本已清空。")


class Checks(unittest.TestCase):
    def setUp(self):
        self.lab = Lab()
        self.addCleanup(self.lab.close)

    def test_empty(self):
        self.assertEqual(self.lab.balance(), (0,0,0))

    def test_pending(self):
        self.lab.settle()
        self.assertEqual(self.lab.count(), 0)
        self.assertEqual(self.lab.balance(), (0,0,0))

    def test_finish_only(self):
        self.lab.finish()
        self.assertEqual(self.lab.count(), 0)

    def test_amounts(self):
        self.lab.finish()
        self.lab.settle()
        self.assertEqual(self.lab.balance(), (10,5,1))

    def test_one_receipt(self):
        for _ in range(3):
            self.lab.finish()
            self.lab.settle()
        self.assertEqual(self.lab.count(), 1)
        self.assertEqual(self.lab.balance(), (10,5,1))

    def test_independent_sessions(self):
        self.lab.finish()
        self.lab.settle()
        fresh = Lab()
        self.addCleanup(fresh.close)
        self.assertEqual(fresh.balance(), (0,0,0))
        self.assertEqual(fresh.count(), 0)
        self.assertEqual(self.lab.balance(), (10,5,1))


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        demo()
    elif sys.argv[1:] == ["--test"]:
        unittest.main(argv=[sys.argv[0]], verbosity=2)
    elif not sys.argv[1:]:
        play()
    else:
        raise SystemExit("用法：python3 -I lab.py [--demo | --test]")
