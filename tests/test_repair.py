import unittest

from repair import decode_signal, evaluate, minimal_distinction, task_set


class RepairContracts(unittest.TestCase):
    def test_modular_arithmetic_and_unsigned_comparison(self):
        self.assertEqual(evaluate('add', 2, (3, 2, 0)), 1)
        self.assertEqual(evaluate('sub', 2, (0, 1, 0)), 3)
        self.assertEqual(evaluate('less', 2, (3, 0, 0)), 0)
        self.assertEqual(evaluate('mux', 2, (3, 1, 0)), 1)

    def test_minimum_hamming_distinction_is_not_just_a_shorter_string(self):
        values, queries = minimal_distinction({'width': 2, 'operation': 'add'}, 'xor')
        self.assertEqual(values, (1, 1, 0))
        self.assertEqual(sum(v.bit_count() for v in values), 2)
        self.assertGreater(queries, 1)

    def test_bus_and_scalar_witness_decoding(self):
        witness = {'signal': [{'name': 'a', 'wave': '=', 'data': ['1010']}, {'name': 's', 'wave': '1'}]}
        self.assertEqual(decode_signal(witness, 'a'), 10)
        self.assertEqual(decode_signal(witness, 's'), 1)
        with self.assertRaises(ValueError):
            decode_signal({'signal': [{'name': 'a', 'wave': 'x'}]}, 'a')

    def test_fixed_task_library_has_no_initial_correct_candidate(self):
        tasks = task_set()
        self.assertEqual(len({task['id'] for task in tasks}), 24)
        self.assertEqual(sum(task['split'] == 'held_out' for task in tasks), 12)
        for task in tasks:
            self.assertNotEqual(task['order'][0], task['operation'])
            self.assertIn(task['operation'], task['order'])


if __name__ == '__main__':
    unittest.main()
