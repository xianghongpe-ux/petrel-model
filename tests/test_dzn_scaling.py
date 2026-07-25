#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║                    海燕党 · PETREL AI PARTY                 ║
║               DZN 千节点扩容 — 测试套件                      ║
║  测试项: 分片管理 / 激励机制 / 政策模拟器 / 二级熔断         ║
║  作者: 刘海燕（LIU HAIYAN）                                  ║
╚══════════════════════════════════════════════════════════════╝
"""

import json
import os
import random
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dzn"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "05-tool", "community"))

from dzn_sharding import (
    ShardManager,
    Shard,
    ShardNode,
    ShardRole,
    ShardStatus,
    CrossShardTask,
    GENESIS_EPITAPH as SHARD_EPITAPH,
)
from incentive_tuning import (
    IncentiveEngine,
    IncentiveConfig,
    Contributor,
    GENESIS_EPITAPH as INCENTIVE_EPITAPH,
)
from policy_simulator import (
    PolicySimulator,
    PolicyAgent,
    AgentType,
    PolicyDomain,
    Policy,
    CityData,
    GENESIS_EPITAPH as POLICY_EPITAPH,
)
from circuit_breaker_drill import (
    CircuitBreakerCore,
    CircuitBreakerState,
    BreachLevel,
    BreakerStatus,
    VoteChoice,
    DrillEngine,
    GENESIS_EPITAPH as CB_EPITAPH,
)
from community_split import (
    CommunitySplitEngine,
    Community,
    CommunityDomain,
    SplitProposal,
    GENESIS_EPITAPH as SPLIT_EPITAPH,
)
from fork_toolchain import (
    ForkToolchain,
    Fork,
    ForkStatus,
    CrossForkPR,
    GENESIS_EPITAPH as FORK_EPITAPH,
)
from hackathon_platform import (
    HackathonPlatform,
    Hackathon,
    HackathonStatus,
    ProjectDomain,
    GENESIS_EPITAPH as HACK_EPITAPH,
)


# ═══════════════════════════════════════════════════════════
# DZN 分片管理测试
# ═══════════════════════════════════════════════════════════

class TestShardManager(unittest.TestCase):
    """DZN 分片管理器测试"""

    def setUp(self):
        self.manager = ShardManager(num_shards=4)

    def test_01_genesis_epitaph(self):
        """创世铭文存在"""
        self.assertTrue(SHARD_EPITAPH)
        self.assertIn("分而治之", SHARD_EPITAPH)

    def test_02_initial_shards(self):
        """初始分片正确"""
        stats = self.manager.get_stats()
        self.assertEqual(stats["total_shards"], 4)
        self.assertEqual(stats["total_nodes"], 4)  # 每分片一个leader

    def test_03_register_node(self):
        """节点注册和路由"""
        import asyncio
        async def test():
            sid = await self.manager.register_node("test-node-1", compute_power=2.0)
            self.assertIn(sid, self.manager.shards)
            self.assertIn("test-node-1", self.manager.node_registry)
        asyncio.run(test())

    def test_04_shard_split(self):
        """分片分裂"""
        import asyncio
        async def test():
            # 先填充节点
            for i in range(60):
                await self.manager.register_node(f"split-node-{i}")
            old, new = await self.manager.split_shard(0)
            self.assertIn(old, self.manager.shards)
            self.assertIn(new, self.manager.shards)
        asyncio.run(test())

    def test_05_cross_shard_task(self):
        """跨片任务"""
        task = self.manager.route_task({"test": True}, target_region="cn-east")
        self.assertIsNotNone(task)
        self.assertEqual(task.payload["test"], True)

    def test_06_stats(self):
        """统计信息"""
        stats = self.manager.get_stats()
        self.assertIn("total_shards", stats)
        self.assertIn("live_nodes", stats)

    def test_07_thousand_node_simulation(self):
        """千节点模拟(轻量版)"""
        import asyncio
        async def test():
            m = ShardManager(num_shards=8)
            for i in range(200):
                await m.register_node(f"mass-{i:04d}")
            stats = m.get_stats()
            self.assertGreaterEqual(stats["total_nodes"], 200)
        asyncio.run(test())

    def test_08_heartbeat(self):
        """心跳检测"""
        import asyncio
        async def test():
            await self.manager.register_node("hb-node")
            result = await self.manager.heartbeat("hb-node")
            self.assertTrue(result)
            result = await self.manager.heartbeat("nonexistent")
            self.assertFalse(result)
        asyncio.run(test())

    def test_09_rebalance(self):
        """重均衡"""
        import asyncio
        async def test():
            m = ShardManager(num_shards=3)
            for i in range(90):
                await m.register_node(f"rb-{i}")
            ops = await m.rebalance()
            self.assertIsInstance(ops, list)
        asyncio.run(test())

    def test_10_export_topology(self):
        """拓扑导出"""
        topo = self.manager.export_topology()
        self.assertIn("shards", topo)
        self.assertIn("routing_table", topo)
        self.assertEqual(topo["version"], "4.0")


# ═══════════════════════════════════════════════════════════
# 激励机制测试
# ═══════════════════════════════════════════════════════════

class TestIncentiveEngine(unittest.TestCase):
    """激励机制引擎测试"""

    def setUp(self):
        self.engine = IncentiveEngine()

    def test_01_genesis(self):
        self.assertTrue(INCENTIVE_EPITAPH)
        self.assertIn("功不唐捐", INCENTIVE_EPITAPH)

    def test_02_register_contributor(self):
        c = self.engine.register("node-1", compute_power=5.0)
        self.assertEqual(c.reputation, 1.0)
        self.assertAlmostEqual(c.compute_power, 5.0)

    def test_03_reward_distribution(self):
        self.engine.register("big-node", compute_power=10.0)
        self.engine.register("small-node", compute_power=1.0)
        record = self.engine.distribute_rewards({"big-node": 10, "small-node": 1})
        self.assertGreater(record.total_reward, 0)
        self.assertEqual(len(record.distribution), 2)

    def test_04_anti_oligarchy(self):
        config = IncentiveConfig(oligarchy_threshold=0.3)
        engine = IncentiveEngine(config)
        engine.register("oligarch", compute_power=100.0)
        engine.register("peasant-1", compute_power=1.0)
        engine.register("peasant-2", compute_power=1.0)
        engine.distribute_rewards({"oligarch": 100, "peasant-1": 1, "peasant-2": 1})
        oligarch = engine.contributors["oligarch"]
        self.assertTrue(oligarch.is_oligarch)

    def test_05_gini_coefficient(self):
        self.engine.register("a", compute_power=1.0)
        self.engine.register("b", compute_power=1.0)
        self.engine.distribute_rewards({"a": 5, "b": 5})
        gini = self.engine.compute_gini()
        self.assertGreaterEqual(gini, 0.0)

    def test_06_slash(self):
        self.engine.register("bad-node", compute_power=1.0, stake=100)
        old_rep = self.engine.contributors["bad-node"].reputation
        self.engine.slash("bad-node", "测试罚没", penalty=30)
        self.assertLess(self.engine.contributors["bad-node"].reputation, old_rep)

    def test_07_tier_promotion(self):
        c = self.engine.register("loyal-node", compute_power=1.0)
        c.join_round = 0
        # 模拟300轮晋升
        for r in range(1, 301):
            self.engine.round_num = r
            c.tier = self.engine._compute_tier(r)
        from incentive_tuning import NodeTier
        self.assertIn(c.tier, (NodeTier.GOLD, NodeTier.PLATINUM))

    def test_08_summary(self):
        self.engine.register("x", compute_power=1.0)
        self.engine.distribute_rewards({"x": 3})
        summary = self.engine.get_summary()
        self.assertIn("contributors", summary)
        self.assertIn("gini_coefficient", summary)


# ═══════════════════════════════════════════════════════════
# 政策模拟器测试
# ═══════════════════════════════════════════════════════════

class TestPolicySimulator(unittest.TestCase):
    """政策模拟引擎测试"""

    def setUp(self):
        self.sim = PolicySimulator()

    def test_01_genesis(self):
        self.assertTrue(POLICY_EPITAPH)
        self.assertIn("运筹帷幄", POLICY_EPITAPH)

    def test_02_city_data(self):
        summary = self.sim.city.get_summary()
        self.assertIn("population", summary)
        self.assertGreater(summary["population"], 0)

    def test_03_create_policy(self):
        policy = self.sim.create_policy(
            PolicyDomain.TAX,
            "测试税率",
            "测试",
            {"tax_rate": (0.01, 0.0, 0.1)},
        )
        self.assertEqual(policy.domain, PolicyDomain.TAX)
        self.assertEqual(len(policy.parameters), 1)

    def test_04_simulate_tax(self):
        policy = self.sim.create_policy(
            PolicyDomain.TAX, "增税方案", "提高税率模拟",
            {"tax_rate": (0.02, 0.0, 0.1)},
        )
        result = self.sim.run(policy, steps=10)
        self.assertIn("avg_satisfaction", result.final_metrics)
        self.assertIn("gini_coefficient", result.final_metrics)
        self.assertGreater(len(result.steps), 0)

    def test_05_simulate_education(self):
        policy = self.sim.create_policy(
            PolicyDomain.EDUCATION, "教育投资", "增加教育预算",
            {"funding_increase": (0.1, 0.0, 0.5)},
            cost=5000000,
        )
        result = self.sim.run(policy, steps=10)
        self.assertGreater(result.final_metrics["avg_satisfaction"], 0)

    def test_06_multi_scenario_compare(self):
        """多方案比较"""
        p1 = self.sim.create_policy(
            PolicyDomain.TAX, "减税", "", {"tax_rate": (-0.01, -0.1, 0.1)},
        )
        p2 = self.sim.create_policy(
            PolicyDomain.ECONOMIC, "刺激", "", {"stimulus_amount": (0.5, 0, 2.0)},
        )
        r1 = self.sim.run(p1, steps=5)
        r2 = self.sim.run(p2, steps=5)
        self.assertIsNotNone(r1.final_metrics)
        self.assertIsNotNone(r2.final_metrics)

    def test_07_agent_types(self):
        """智能体类型分布"""
        summary = self.sim.simulator.get_agent_summary()
        self.assertIn("type_distribution", summary)
        self.assertGreater(summary["total_agents"], 0)


# ═══════════════════════════════════════════════════════════
# 二级熔断测试
# ═══════════════════════════════════════════════════════════

class TestCircuitBreaker(unittest.TestCase):
    """二级熔断测试"""

    def setUp(self):
        self.core = CircuitBreakerCore(total_nodes=100)

    def test_01_genesis(self):
        self.assertTrue(CB_EPITAPH)
        self.assertIn("防微杜渐", CB_EPITAPH)

    def test_02_normal_state(self):
        state = self.core.check_health()
        self.assertEqual(state.level, BreachLevel.NONE)
        self.assertEqual(state.status, BreakerStatus.CLOSED)

    def test_03_level1_trigger(self):
        self.core.inject_failure(20)  # 20%
        state = self.core.check_health()
        self.assertEqual(state.level, BreachLevel.LEVEL1)
        self.assertGreaterEqual(state.anomaly_ratio, 0.15)

    def test_04_level2_trigger(self):
        self.core.inject_failure(35)  # 35%
        state = self.core.check_health()
        self.assertEqual(state.level, BreachLevel.LEVEL2)

    def test_05_community_vote(self):
        self.core.inject_failure(35)
        self.core.check_health()
        self.core.start_level2_vote()
        self.assertTrue(self.core.state.is_vote_active)

        # 模拟投票
        for i in range(30):
            self.core.cast_vote(f"voter-{i}", VoteChoice.PAUSE, weight=1.0)
        tally = self.core.tally_votes()
        self.assertIn("pause", tally)
        self.assertGreater(tally["pause"], 0.5)

    def test_06_recovery(self):
        self.core.inject_failure(40)
        self.core.check_health()
        self.core.recover_nodes(40)
        # 逐轮恢复，每次 check_health 推进 recovery_progress
        for _ in range(60):
            self.core.check_health()
        state = self.core.check_health()
        # 恢复后应为 CLOSED (recovery_progress 经过多轮达到 1.0)
        self.assertEqual(state.status, BreakerStatus.CLOSED)

    def test_07_stats(self):
        stats = self.core.get_stats()
        self.assertIn("level1_threshold", stats)

    def test_08_drill_engine(self):
        """完整演练"""
        import asyncio
        async def test():
            engine = DrillEngine(total_nodes=100)
            report = engine.run_standard_drill()
            self.assertGreater(len(report.steps), 0)
            self.assertIn("成功", report.summary)
        asyncio.run(test())


# ═══════════════════════════════════════════════════════════
# 社区分裂测试
# ═══════════════════════════════════════════════════════════

class TestCommunitySplit(unittest.TestCase):
    """社区分裂测试"""

    def setUp(self):
        self.engine = CommunitySplitEngine()

    def test_01_genesis(self):
        self.assertTrue(SPLIT_EPITAPH)
        self.assertIn("树大分枝", SPLIT_EPITAPH)

    def test_02_create_community(self):
        c = self.engine.create_community("测试社区", CommunityDomain.TECHNOLOGY)
        self.assertEqual(c.name, "测试社区")
        self.assertEqual(c.domain, CommunityDomain.TECHNOLOGY)
        self.assertEqual(c.member_count, 1)  # 创始人

    def test_03_add_members(self):
        c = self.engine.create_community("测试社区")
        for i in range(155):
            self.engine.add_member(c.community_id, f"成员{i}")
        self.assertTrue(c.is_overflowing)
        self.assertTrue(c.can_split)

    def test_04_create_proposal(self):
        c = self.engine.create_community("待分裂社区")
        for i in range(155):
            self.engine.add_member(c.community_id, f"成员{i}")
        proposal = self.engine.create_split_proposal(
            c.community_id, c.members[0].member_id, "测试分裂"
        )
        self.assertIsNotNone(proposal)
        self.assertEqual(proposal.status.value, "proposal_created")

    def test_05_full_split_flow(self):
        """完整分裂流程"""
        c = self.engine.create_community("完整测试社区")
        for i in range(155):
            self.engine.add_member(c.community_id, f"成员{i}")
        proposal = self.engine.create_split_proposal(
            c.community_id, c.members[0].member_id,
        )
        self.assertIsNotNone(proposal)
        # 投票通过
        for m in c.members[:30]:
            self.engine.submit_vote(proposal.proposal_id, m.member_id, True)
        result = self.engine.execute_split(proposal.proposal_id)
        self.assertIsNotNone(result)
        self.assertGreater(result.members_moved, 0)

    def test_06_lineage(self):
        c = self.engine.create_community("根社区")
        lineage = self.engine.get_lineage(c.community_id)
        self.assertIn("根社区", lineage)


# ═══════════════════════════════════════════════════════════
# 分叉工具链测试
# ═══════════════════════════════════════════════════════════

class TestForkToolchain(unittest.TestCase):
    """分叉工具链测试"""

    def setUp(self):
        self.tc = ForkToolchain()

    def test_01_genesis(self):
        self.assertTrue(FORK_EPITAPH)
        self.assertIn("同源异流", FORK_EPITAPH)

    def test_02_genesis_fork_exists(self):
        self.assertIn("genesis", self.tc.forks)
        self.assertEqual(self.tc.forks["genesis"].name, "海燕党主仓库")

    def test_03_register_fork(self):
        f = self.tc.register_fork("测试分叉", "测试", tags=["test"])
        self.assertEqual(f.parent_id, "genesis")

    def test_04_cross_fork_pr(self):
        f = self.tc.register_fork("分叉A", "测试")
        pr = self.tc.create_cross_fork_pr(
            "测试回流", "测试描述",
            f.fork_id, "genesis", "author-1",
        )
        self.assertEqual(pr.status.value, "pending")

    def test_05_pr_review_and_merge(self):
        f = self.tc.register_fork("分叉B", "测试")
        pr = self.tc.create_cross_fork_pr(
            "回流PR", "描述", f.fork_id, "genesis", "author-1",
        )
        for i in range(4):
            self.tc.review_pr(pr.pr_id, f"reviewer-{i}", True, "通过")
        self.tc.merge_pr(pr.pr_id)
        self.assertEqual(pr.status.value, "merged")

    def test_06_lineage_visualization(self):
        self.tc.register_fork("子叉A", "")
        self.tc.register_fork("子叉B", "")
        viz = self.tc.visualize()
        self.assertIn("graph TD", viz)
        self.assertIn("海燕党主仓库", viz)

    def test_07_stats(self):
        stats = self.tc.get_stats()
        self.assertIn("total_forks", stats)
        self.assertGreater(stats["total_forks"], 0)


# ═══════════════════════════════════════════════════════════
# 黑客松平台测试
# ═══════════════════════════════════════════════════════════

class TestHackathonPlatform(unittest.TestCase):
    """黑客松平台测试"""

    def setUp(self):
        self.platform = HackathonPlatform()

    def test_01_genesis(self):
        self.assertTrue(HACK_EPITAPH)
        self.assertIn("聚智成城", HACK_EPITAPH)

    def test_02_create_hackathon(self):
        h = self.platform.create_hackathon("测试黑客松", "去中心化治理")
        self.assertEqual(h.status, HackathonStatus.REGISTRATION)
        self.assertEqual(len(h.criteria), 5)

    def test_03_registration(self):
        h = self.platform.create_hackathon("测试", "治理")
        p = self.platform.register(h.hackathon_id, "张三", ["python", "治理"])
        self.assertIsNotNone(p)

    def test_04_team_formation(self):
        h = self.platform.create_hackathon("测试", "治理")
        ids = []
        for name in ["A", "B", "C"]:
            p = self.platform.register(h.hackathon_id, name)
            ids.append(p.participant_id)
        team = self.platform.form_team(h.hackathon_id, "测试团队", ids, "项目X", ProjectDomain.GOVERNANCE)
        self.assertIsNotNone(team)
        self.assertEqual(team.member_count, 3)

    def test_05_full_flow(self):
        """完整黑客松流程"""
        h = self.platform.create_hackathon("完整测试", "治理")
        ids = []
        for name in ["成员1", "成员2", "成员3"]:
            p = self.platform.register(h.hackathon_id, name)
            ids.append(p.participant_id)
        team = self.platform.form_team(h.hackathon_id, "团队", ids, "项目", ProjectDomain.GOVERNANCE)
        self.platform.start_building(h.hackathon_id)
        self.platform.submit_project(h.hackathon_id, team.team_id, "https://example.com")
        self.platform.start_judging(h.hackathon_id)
        self.platform.submit_score(h.hackathon_id, "评委1", team.team_id,
                                    {"技术创新性": 8, "治理可行性": 7, "团队协作": 9,
                                     "演示质量": 8, "社区影响": 7})
        self.platform.finalize_results(h.hackathon_id)
        self.assertIsNotNone(team.rank)

    def test_06_top_teams(self):
        h = self.platform.create_hackathon("排名测试", "治理")
        id1, id2 = [], []
        for name in ["A", "B", "C"]:
            p = self.platform.register(h.hackathon_id, name)
            id1.append(p.participant_id)
        for name in ["D", "E", "F"]:
            p = self.platform.register(h.hackathon_id, name)
            id2.append(p.participant_id)
        t1 = self.platform.form_team(h.hackathon_id, "团队1", id1, "项目1", ProjectDomain.GOVERNANCE)
        t2 = self.platform.form_team(h.hackathon_id, "团队2", id2, "项目2", ProjectDomain.TECHNOLOGY)
        self.platform.start_building(h.hackathon_id)
        self.platform.start_judging(h.hackathon_id)
        for team in [t1, t2]:
            self.platform.submit_score(h.hackathon_id, "评委", team.team_id,
                                        {"技术创新性": 8, "治理可行性": 7, "团队协作": 9,
                                         "演示质量": 8, "社区影响": 7})
        self.platform.finalize_results(h.hackathon_id)
        top = self.platform.get_top_teams(h.hackathon_id, 1)
        self.assertEqual(len(top), 1)
        self.assertIsNotNone(top[0].rank)


# ═══════════════════════════════════════════════════════════
# 集成测试 — 扩容
# ═══════════════════════════════════════════════════════════

class TestIntegratedScaling(unittest.TestCase):
    """DZN 扩容集成测试"""

    def test_01_thousand_nodes_end_to_end(self):
        """千节点端到端测试"""
        import asyncio
        async def test():
            m = ShardManager(num_shards=8)
            # 注册1000节点
            for i in range(1000):
                await m.register_node(f"node-{i:04d}")
            stats = m.get_stats()
            self.assertGreaterEqual(stats["total_nodes"], 1000)

            # 负载均衡
            ops = await m.rebalance()
            self.assertIsInstance(ops, list)

            # 跨片任务
            task = m.route_task({"type": "test"})
            result = await m.dispatch_task(task.task_id)
            self.assertIsNotNone(result)
        asyncio.run(test())

    def test_02_incentive_with_large_cluster(self):
        """大规模激励机制"""
        engine = IncentiveEngine()
        for i in range(200):
            engine.register(f"node-{i}", compute_power=random.uniform(0.5, 5.0))

        for r in range(50):
            tasks = {}
            for cid in engine.contributors:
                tasks[cid] = int(engine.contributors[cid].compute_power * random.uniform(0.5, 1.5))
            engine.distribute_rewards(tasks)

        summary = engine.get_summary()
        self.assertLess(summary["gini_coefficient"], 0.9)  # 不应极端不均
        self.assertEqual(summary["contributors"], 200)

    def test_03_circuit_breaker_at_scale(self):
        """大规模熔断测试"""
        core = CircuitBreakerCore(total_nodes=500)

        # 注入 100 个故障
        core.inject_failure(100)
        state = core.check_health()
        self.assertEqual(state.level, BreachLevel.LEVEL1)

        # 再注入 100 个
        core.inject_failure(100)
        state = core.check_health()
        self.assertEqual(state.level, BreachLevel.LEVEL2)

        # 恢复全部 — 逐轮推进恢复进度
        core.recover_nodes(500)
        for _ in range(80):
            core.check_health()
        state = core.check_health()
        self.assertEqual(state.status, BreakerStatus.CLOSED)


if __name__ == "__main__":
    unittest.main(verbosity=2)
