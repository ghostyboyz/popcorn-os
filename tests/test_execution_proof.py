#!/usr/bin/env python3
"""
Unit tests for execution proof validation and certificate generation
"""

import unittest
import numpy as np
from datetime import datetime
from proofs.execution_proof_validator import (
    ExecutionProofValidator, SensorLog, SwarmConsensusEngine
)

class TestExecutionProofValidator(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = ExecutionProofValidator()
        
        # Create valid skew-symmetric matrix
        self.W_valid = np.array([
            [0, -0.1, 0],
            [0.1, 0, -0.05],
            [0, 0.05, 0],
        ])
        
        # Create sensor log
        self.log = SensorLog(
            robot_id=0,
            initial_vector=np.array([1.0, 0.5, 0.2]),
            target_vector=np.array([1.05, 0.48, 0.19]),
            path_taken=[np.array([1.0, 0.5, 0.2])],
            tof_readings=[2.5],
            imu_data={},
            energy_used=0.05,
            duration_seconds=5.0,
            timestamp=datetime.now().timestamp(),
        )
    
    def test_validate_valid_matrix(self):
        """Test validation of valid execution"""
        is_valid, msg = self.validator.validate_proof(self.W_valid, self.log)
        self.assertTrue(is_valid)
    
    def test_reject_non_skew_symmetric(self):
        """Test rejection of non-skew-symmetric matrix"""
        W_bad = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        is_valid, msg = self.validator.validate_proof(W_bad, self.log)
        self.assertFalse(is_valid)
    
    def test_certificate_generation(self):
        """Test execution certificate generation"""
        cert = self.validator.generate_certificate(
            self.W_valid, self.log, robot_hardware_id="robot_0"
        )
        
        self.assertIsNotNone(cert)
        self.assertEqual(cert.robot_id, 0)
        self.assertGreater(cert.efficiency_score, 0)
    
    def test_certificate_acceptance(self):
        """Test certificate acceptance into chain"""
        cert = self.validator.generate_certificate(self.W_valid, self.log)
        
        if cert:
            accepted = self.validator.accept_certificate(cert)
            self.assertTrue(accepted or cert.efficiency_score <= 0.7)
    
    def test_chain_building(self):
        """Test building proof chain"""
        for i in range(3):
            log = SensorLog(
                robot_id=0,
                initial_vector=np.array([1.0, 0.5, 0.2]),
                target_vector=np.array([1.05, 0.48, 0.19]),
                path_taken=[],
                tof_readings=[2.5],
                imu_data={},
                energy_used=0.05,
                duration_seconds=5.0,
                timestamp=datetime.now().timestamp() + i,
            )
            
            cert = self.validator.generate_certificate(self.W_valid, log)
            if cert:
                self.validator.accept_certificate(cert)
        
        self.assertGreater(self.validator.get_chain_depth(), 0)

class TestSwarmConsensusEngine(unittest.TestCase):
    
    def test_swarm_initialization(self):
        """Test swarm engine creation"""
        engine = SwarmConsensusEngine(num_robots=10)
        self.assertEqual(len(engine.validators), 10)
    
    def test_consensus_state(self):
        """Test consensus state reporting"""
        engine = SwarmConsensusEngine(num_robots=5)
        consensus = engine.get_swarm_consensus()
        
        self.assertEqual(consensus['num_robots'], 5)
        self.assertIn('avg_chain_depth', consensus)

if __name__ == '__main__':
    unittest.main()