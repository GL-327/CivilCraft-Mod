package com.civilcraft.politics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.politics.Npcs.Persona;
import com.civilcraft.politics.Npcs.Temperament;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class NpcsTest {
	@Test
	void theRosterHasAboutADozenDistinctPersonasWithAPlatformEach() {
		assertEquals(12, Npcs.ROSTER.size());
		Set<String> names = new HashSet<>();
		Set<UUID> ids = new HashSet<>();
		for (Persona persona : Npcs.ROSTER) {
			names.add(persona.name());
			ids.add(persona.uuid());
			assertTrue(persona.platform().size() >= 2 && persona.platform().size() <= 3, persona.name());
			assertEquals(persona.platform().size(), new HashSet<>(persona.platform()).size());
			assertEquals(persona, Npcs.of(persona.uuid()));
			assertEquals(persona, Npcs.byKey(persona.id()));
			assertTrue(Npcs.is(persona.uuid()));
		}
		assertEquals(12, names.size());
		assertEquals(12, ids.size());
		assertNull(Npcs.of(UUID.randomUUID()));
	}

	@Test
	void everyElectionDrawsThreeToFiveDistinctPersonas() {
		Random random = new Random(11);
		Set<Integer> sizes = new HashSet<>();
		for (int i = 0; i < 200; i++) {
			List<Persona> slate = Npcs.draw(random);
			sizes.add(slate.size());
			assertTrue(slate.size() >= Npcs.MIN_SLATE && slate.size() <= Npcs.MAX_SLATE);
			assertEquals(slate.size(), new HashSet<>(slate).size());
		}
		assertEquals(Set.of(3, 4, 5), sizes);
	}

	@Test
	void temperamentDecidesHowAnIncidentIsAnswered() {
		// Two paid answers then "Do nothing".
		List<Long> costs = List.of(300_000L, 150_000L, 0L);
		assertEquals(0, Npcs.answer(Temperament.BOLD, costs, 1_000_000));
		assertEquals(1, Npcs.answer(Temperament.CAREFUL, costs, 1_000_000));
		assertEquals(0, Npcs.answer(Temperament.STEADY, costs, 1_000_000));
		assertEquals(2, Npcs.answer(Temperament.FRUGAL, costs, 1_000_000));
	}

	@Test
	void aPersonaNeverPicksWhatTheTreasuryCannotPayFor() {
		List<Long> costs = List.of(300_000L, 150_000L, 0L);
		assertEquals(1, Npcs.answer(Temperament.BOLD, costs, 200_000));
		assertEquals(1, Npcs.answer(Temperament.STEADY, costs, 200_000));
		assertEquals(2, Npcs.answer(Temperament.BOLD, costs, 100_000));
		assertEquals(2, Npcs.answer(Temperament.CAREFUL, costs, 0));
		assertNotNull(Temperament.BOLD.about);
	}
}
