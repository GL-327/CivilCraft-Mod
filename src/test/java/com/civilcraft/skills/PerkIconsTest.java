package com.civilcraft.skills;

import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashSet;
import java.util.Set;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.item.Item;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class PerkIconsTest {
	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	@Test
	void everyPerkHasAPictureOfItsOwnOnItsPage() {
		for (Skill skill : Skill.values()) {
			Set<Item> seen = new HashSet<>();
			for (int milestone : Perk.MILESTONES) {
				for (Perk perk : Perk.at(skill, milestone)) {
					Item icon = PerkIcons.of(perk);
					assertNotNull(icon, perk.id);
					assertTrue(seen.add(icon), perk.id + " looks like another perk of " + skill.displayName);
				}
			}
		}
	}
}
