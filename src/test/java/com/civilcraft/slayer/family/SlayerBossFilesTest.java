package com.civilcraft.slayer.family;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.mobs.boss.file.BossFiles;
import com.civilcraft.slayer.SlayerTier;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The seven bounty specimens have a file for each tier. */
class SlayerBossFilesTest {
	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	@Test
	void everyBountyTierHasAFile() {
		List<SlayerTier> tiers = List.of(ZombieSlayer.T1, ZombieSlayer.T2, SpiderSlayer.T1, SpiderSlayer.T2, SkeletonSlayer.T1, SkeletonSlayer.T2,
			SlimeSlayer.T1, SlimeSlayer.T2, EndermanSlayer.T1, EndermanSlayer.T2, PiglinSlayer.T1, PiglinSlayer.T2, WardenSlayer.T1, WardenSlayer.T2);
		List<String> missing = new ArrayList<>();
		for (SlayerTier tier : tiers) {
			if (BossFiles.get(tier.boss().id()) == null) {
				missing.add(tier.boss().id());
			}
		}
		assertTrue(missing.isEmpty(), "no boss file for " + missing);
	}
}
