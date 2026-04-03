# Theory Generation Rules

Proven patterns for generating improvement hypotheses.

## Prompt/Skill Optimization Rules

### Structure Rules
- **S1**: Shorter is usually better — remove redundancy, keep essentials
- **S2**: Decision trees at the top improve routing accuracy
- **S3**: Concrete examples reduce hallucination by 30-50%
- **S4**: Common mistakes sections prevent known failure modes
- **S5**: Output templates ensure consistent formatting
- **S6**: Progressive disclosure reduces context overload
- **S7**: Separate activation criteria from execution instructions
- **S8**: Think-before-acting preambles improve planning quality

### Constraint Rules
- **C1**: Explicit DO NOT constraints are more effective than implied ones
- **C2**: Negative constraints should be at the top, not buried
- **C3**: Limit the number of constraints to 8-10 (cognitive load)
- **C4**: Frame constraints positively when possible ("Do Y" > "Don't X")

### Behavior Rules
- **B1**: Imperative voice increases compliance over descriptive
- **B2**: Numbered steps are more actionable than bullet points
- **B3**: Tables are more token-efficient than prose for comparisons
- **B4**: Reference files should be loaded on-demand, not all at once
- **B5**: Light mode for simple tasks avoids unnecessary overhead

## Script/Code Optimization Rules

### Validation Rules
- **V1**: Input validation catches errors before execution
- **V2**: Type checking prevents silent failures
- **V3**: Edge case coverage prevents runtime crashes
- **V4**: Backward compatibility ensures no regression

### Error Handling Rules
- **E1**: Structured error codes enable automated diagnosis
- **E2**: Graceful degradation prevents total failure
- **E3**: Fallback mechanisms provide alternative paths
- **E4**: Timeout handling prevents infinite hangs
- **E5**: Checkpoint/resume prevents wasted work

### Performance Rules
- **P1**: Early exit on failure saves resources
- **P2**: Batch operations reduce I/O overhead
- **P3**: Caching repeated computations saves time
- **P4**: Lazy loading reduces startup cost

## System Optimization Rules

### Robustness Rules
- **R1**: Snapshot-and-restore ensures clean state on retry
- **R2**: Dependency validation catches integration issues
- **R3**: Quality gates prevent bad integrations
- **R4**: Rollback plans enable safe experimentation

### Observability Rules
- **O1**: Structured status enables automated monitoring
- **O2**: Per-component metrics enable targeted optimization
- **O3**: Lessons learned capture improves future decisions
- **O4**: Real-time updates enable faster intervention

## Theory Quality Checklist

A good theory must:
- [ ] Be testable (can we measure if it works?)
- [ ] Be isolated (can we test it independently?)
- [ ] Be specific (what exactly changes?)
- [ ] Have a clear hypothesis (why should it improve?)
- [ ] Have a clear success criterion (how do we know it worked?)
