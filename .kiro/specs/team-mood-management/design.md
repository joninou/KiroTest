# Design Document: Team Mood Management

## Overview

The Team Mood Management system is a web-based application that enables team leaders to monitor team dynamics through daily mood check-ins. Team members submit emoji-based mood selections daily, which are converted to numeric values for aggregation and analysis. The system calculates team mood averages, triggers alerts when morale drops, and provides dashboards for trend analysis.

### Key Design Goals
- Simple, frictionless mood check-in experience for team members
- Real-time mood aggregation and alerting for team leaders
- Historical trend analysis to identify patterns
- Proactive issue detection through threshold-based alerts

## Architecture

### High-Level Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Team Mood Management                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  Team Member UI  │         │  Team Leader UI  │          │
│  │  (Check-in)      │         │  (Dashboard)     │          │
│  └────────┬─────────┘         └────────┬─────────┘          │
│           │                            │                     │
│           └────────────┬───────────────┘                     │
│                        │                                     │
│           ┌────────────▼──────────────┐                     │
│           │   API Layer               │                     │
│           │  - Check-in Handler       │                     │
│           │  - Dashboard Handler      │                     │
│           │  - Alert Handler          │                     │
│           └────────────┬──────────────┘                     │
│                        │                                     │
│           ┌────────────▼──────────────┐                     │
│           │   Business Logic          │                     │
│           │  - Mood Converter         │                     │
│           │  - Average Calculator     │                     │
│           │  - Alert Trigger          │                     │
│           │  - Trend Analyzer         │                     │
│           └────────────┬──────────────┘                     │
│                        │                                     │
│           ┌────────────▼──────────────┐                     │
│           │   Data Layer              │                     │
│           │  - Mood Check-in Store    │                     │
│           │  - Team Member Store      │                     │
│           │  - Alert Store            │                     │
│           └──────────────────────────┘                     │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. Mood Check-In Component

**Responsibility**: Handle team member mood submissions

**Interface**:
```
submitMoodCheckIn(teamMemberId, emoji, timestamp) -> CheckInResult
updateMoodCheckIn(checkInId, newEmoji) -> CheckInResult
getTodayCheckIn(teamMemberId) -> CheckIn | null
```

**Data Model**:
```
CheckIn {
  id: string
  teamMemberId: string
  emoji: string
  numericValue: number (1-5)
  timestamp: datetime
  createdAt: datetime
  updatedAt: datetime
}
```

### 2. Mood Converter Component

**Responsibility**: Convert between emoji and numeric representations

**Interface**:
```
emojiToNumeric(emoji) -> number (1-5)
numericToEmoji(value) -> string
isValidEmoji(emoji) -> boolean
```

**Emoji Mapping**:
- 😢 (very sad) → 1
- 😕 (sad) → 2
- 😐 (neutral) → 3
- 🙂 (happy) → 4
- 😄 (very happy) → 5

### 3. Team Mood Calculator Component

**Responsibility**: Calculate team mood statistics

**Interface**:
```
calculateDailyAverage(teamId, date) -> TeamMoodStats
calculateTrendData(teamId, startDate, endDate) -> TrendData[]
identifyLowMoodMembers(teamId, date, threshold) -> TeamMember[]
```

**Data Model**:
```
TeamMoodStats {
  teamId: string
  date: date
  averageNumeric: number (1-5)
  averageEmoji: string
  totalSubmissions: number
  totalTeamMembers: number
  missingSubmissions: number
  belowThresholdCount: number
}

TrendData {
  date: date
  averageNumeric: number
  averageEmoji: string
  submissionCount: number
}
```

### 4. Alert Manager Component

**Responsibility**: Trigger and manage alerts based on mood thresholds

**Interface**:
```
checkAndTriggerAlert(teamId, currentAverage) -> Alert | null
clearAlert(alertId) -> void
getActiveAlerts(teamId) -> Alert[]
notifyTeamLeader(alert) -> void
```

**Data Model**:
```
Alert {
  id: string
  teamId: string
  triggeredAt: datetime
  currentAverage: number
  belowThresholdCount: number
  status: "active" | "cleared"
  clearedAt: datetime | null
}
```

**Alert Threshold**: Team mood average < 3.0 (below neutral)

### 5. Dashboard Component

**Responsibility**: Aggregate and present team mood data

**Interface**:
```
getDashboardData(teamId, date) -> DashboardData
getHistoricalData(teamId, startDate, endDate) -> HistoricalData
```

**Data Model**:
```
DashboardData {
  todayStats: TeamMoodStats
  teamMembers: TeamMemberMood[]
  activeAlerts: Alert[]
  sevenDayTrend: TrendData[]
}

TeamMemberMood {
  teamMemberId: string
  name: string
  todayMood: string (emoji)
  numericValue: number
  submittedAt: datetime
  consecutiveLowDays: number
}

HistoricalData {
  dateRange: { start: date, end: date }
  dailyAverages: TrendData[]
  memberTrends: MemberTrendData[]
}

MemberTrendData {
  teamMemberId: string
  name: string
  moodHistory: CheckIn[]
  averageForPeriod: number
  trend: "improving" | "declining" | "stable"
}
```

## Data Models

### Core Entities

**Team**
```
{
  id: string
  name: string
  leaderId: string
  createdAt: datetime
  updatedAt: datetime
}
```

**TeamMember**
```
{
  id: string
  teamId: string
  userId: string
  name: string
  email: string
  joinedAt: datetime
  isActive: boolean
}
```

**MoodCheckIn** (see Mood Check-In Component)

**Alert** (see Alert Manager Component)

### Storage Requirements

- Mood check-ins: Indexed by (teamId, date, teamMemberId) for efficient daily queries
- Team members: Indexed by teamId for team roster lookups
- Alerts: Indexed by teamId and status for active alert retrieval
- Historical data: Partitioned by date for trend analysis queries

## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property-Based Testing Overview

Property-based testing (PBT) validates software correctness by testing universal properties across many generated inputs. Each property is a formal specification that should hold for all valid inputs.

#### Core Principles

1. **Universal Quantification**: Every property must contain an explicit "for all" statement
2. **Requirements Traceability**: Each property must reference the requirements it validates
3. **Executable Specifications**: Properties must be implementable as automated tests
4. **Comprehensive Coverage**: Properties should cover all testable acceptance criteria

### Correctness Properties

**Property 1: Emoji to Numeric Conversion Consistency**

*For any* emoji mood value, converting it to numeric and back to emoji SHALL produce the original emoji value.

**Validates: Requirements 2.4**

**Property 2: Team Mood Average Calculation**

*For any* set of team member mood check-ins for a given day, the calculated team mood average SHALL be the arithmetic mean of all numeric mood values.

**Validates: Requirements 3.2, 3.3**

**Property 3: Alert Triggering on Low Mood**

*For any* team with a calculated mood average below 3.0, the system SHALL trigger an alert with the correct average and below-threshold count.

**Validates: Requirements 4.1, 4.3, 4.4**

**Property 4: Alert Clearing on Mood Recovery**

*For any* team with an active alert, when the mood average rises to 3.0 or above, the system SHALL clear the alert status.

**Validates: Requirements 4.5**

**Property 5: Daily Check-In Uniqueness**

*For any* team member on a given day, there SHALL be at most one mood check-in record (updates replace previous submissions, not create duplicates).

**Validates: Requirements 1.4**

**Property 6: Check-In Association**

*For any* submitted mood check-in, the system SHALL correctly associate it with the submitting team member's identity.

**Validates: Requirements 1.5**

**Property 7: Mood Data Persistence**

*For any* submitted mood check-in, querying the system after submission SHALL return the same mood data.

**Validates: Requirements 1.3**

**Property 8: Team Member Inclusion in Calculations**

*For any* active team member, their mood check-in SHALL be included in the team mood average calculation for the day they submitted.

**Validates: Requirements 7.3**

**Property 9: Team Member Exclusion After Removal**

*For any* team member removed from a team, their mood check-ins after removal date SHALL NOT be included in future team mood calculations.

**Validates: Requirements 7.4**

**Property 10: Historical Data Consistency**

*For any* date range query, the returned historical mood data SHALL match the aggregated daily averages calculated from individual check-ins for that period.

**Validates: Requirements 6.1, 6.2**

## Error Handling

### Check-In Submission Errors

- **Invalid emoji**: Return error indicating valid emoji options
- **Duplicate submission (same day)**: Update existing check-in instead of creating new one
- **Missing team member**: Return error indicating team member not found
- **Timestamp in future**: Return error indicating invalid timestamp

### Calculation Errors

- **No submissions for day**: Return stats with 0 average and missing submission count
- **Invalid date range**: Return error with valid date range constraints
- **Team not found**: Return error indicating team does not exist

### Alert Errors

- **Alert already active**: Skip triggering duplicate alert
- **Invalid threshold value**: Use default threshold of 3.0

## Testing Strategy

### Unit Testing

Unit tests verify specific examples, edge cases, and error conditions:

- **Mood Converter**: Test all emoji-to-numeric mappings and reverse conversions
- **Average Calculator**: Test with various team sizes, missing submissions, edge values
- **Alert Trigger**: Test threshold boundary conditions (exactly 3.0, just below, just above)
- **Check-In Storage**: Test create, update, retrieve operations
- **Team Member Management**: Test add, remove, and filtering operations

### Property-Based Testing

Property-based tests verify universal properties across all inputs:

- **Emoji Conversion Round-Trip**: Generate random emoji values, convert to numeric and back
- **Average Calculation Correctness**: Generate random mood values, verify arithmetic mean
- **Alert State Transitions**: Generate mood sequences, verify alert triggering and clearing
- **Data Persistence**: Generate check-ins, verify retrieval matches submission
- **Team Member Filtering**: Generate team compositions, verify calculations include/exclude correctly
- **Historical Consistency**: Generate date ranges and check-ins, verify aggregations match

**Property Test Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with: `Feature: team-mood-management, Property N: [property_text]`
- Tests use randomized input generation to explore input space comprehensively

### Test Coverage Goals

- All acceptance criteria from requirements covered by at least one test
- All error conditions tested with specific examples
- All universal properties tested with property-based tests
- Integration between components tested through end-to-end scenarios
