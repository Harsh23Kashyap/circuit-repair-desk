import unittest

from formal import allowed_source, evidence_status, native_accept, rename_reference, script_for


class EvidenceContracts(unittest.TestCase):
    def test_empty_obligation_behavior_is_preserved_but_not_certified(self):
        self.assertTrue(native_accept([]))
        self.assertEqual(evidence_status([], [], True), 'missing_obligations')

    def test_nonzero_code_is_not_a_counterexample_by_itself(self):
        self.assertEqual(evidence_status([{'status': 'tool_error'}], ['a'], True), 'inconclusive')

    def test_partial_obligations_remain_incomplete(self):
        self.assertEqual(evidence_status([], ['a'], True), 'incomplete_obligations')

    def test_bounded_pass_is_not_an_unbounded_state(self):
        self.assertEqual(evidence_status([{'status': 'bounded_pass'}], ['a'], True), 'bounded_pass')

    def test_counterexample_does_not_disappear_behind_another_error(self):
        self.assertEqual(evidence_status([{'status': 'counterexample'}, {'status': 'timeout'}], ['a', 'b'], True), 'counterexample')

    def test_source_guard_rejects_file_and_process_access(self):
        self.assertFalse(allowed_source('`include "outside.v"'))
        self.assertFalse(allowed_source('initial $readmemh("outside", mem);'))
        self.assertFalse(allowed_source('initial $system("outside");'))
        self.assertTrue(allowed_source('localparam N=$clog2(8); // $system in comment'))

    def test_renaming_reproduces_released_identifier_behavior(self):
        code, names = rename_reference('module a(input x,output y);assign y=x;endmodule')
        self.assertEqual(names, {'a': 'a1'})
        self.assertIn('module a1(', code)
        portless, names = rename_reference('module a; endmodule')
        self.assertEqual(names, {})
        self.assertEqual(portless, 'module a; endmodule')

    def test_command_arguments_are_fixed_and_module_names_bounded(self):
        with self.assertRaises(ValueError):
            script_for('bad;command', 'candidate')
        script = script_for('reference', 'candidate')
        self.assertIn('-seq 50 ', script)
        self.assertIn('-set-init-zero ', script)


if __name__ == '__main__':
    unittest.main()
