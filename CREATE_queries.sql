CREATE SCHEMA IF NOT EXISTS reddit_community;
GRANT ALL PRIVILEGES ON SCHEMA reddit_community TO postgres;
CREATE TABLE reddit_community.user(--
    UserId SERIAL PRIMARY KEY,
    Cakeday TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- created_at
    Username VARCHAR(50) NOT NULL UNIQUE,
    Passwordhash VARCHAR(72) NOT NULL, -- 72 is max length for bcrypt
    Email VARCHAR(100) NOT NULL UNIQUE,
    Karma INT DEFAULT 0,    -- Karma points will calculate by upvotes - downvotes
    LastUsernameChange TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE reddit_community.subreddit(--
    SubredditId SERIAL PRIMARY KEY,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Name VARCHAR(50) NOT NULL UNIQUE,
    Description TEXT NOT NULL,
    FounderId INT NOT NULL,
    FOREIGN KEY (FounderId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.post(--
    PostId SERIAL PRIMARY KEY,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Title VARCHAR(255) NOT NULL,
    Content TEXT NOT NULL,
    Posttype VARCHAR(50) NOT NULL CHECK (Posttype IN ('regular', 'poll')),
    SubredditId INT NOT NULL,
    UserId INT NOT NULL,
    Filepath TEXT DEFAULT NULL,
    FOREIGN KEY (SubredditId) REFERENCES reddit_community.subreddit(SubredditId) ON DELETE CASCADE,
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.regular_post(--
    PostId INT NOT NULL,
    Tag_name VARCHAR(50) DEFAULT NULL,
    PRIMARY KEY (PostId),
    FOREIGN KEY (PostId) REFERENCES reddit_community.post(PostId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.poll_post(--
    PostId INT NOT NULL,
    PRIMARY KEY (PostId),
    FOREIGN KEY (PostId) REFERENCES reddit_community.post(PostId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.option(--
    OptionId SERIAL UNIQUE,
    PollId INT NOT NULL,
    OptionName VARCHAR(255) NOT NULL,
    OptionNumber INT DEFAULT 0,
    PRIMARY KEY (OptionId, PollId),
    FOREIGN KEY (PollId) REFERENCES reddit_community.poll_post(PostId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.choose(--
    OptionId INT NOT NULL,
    UserId INT NOT NULL,
    PRIMARY KEY (OptionId, UserId),
    FOREIGN KEY (OptionId) REFERENCES reddit_community.option(OptionId) ON DELETE CASCADE,
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.comment(--
    CommentId SERIAL UNIQUE, -- Need UNIQUE because we have Parentcommentid attribute
    PostId INT NOT NULL,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Parentcommentid INT DEFAULT NULL,
    Content TEXT NOT NULL,
    UserId INT NOT NULL,
    PRIMARY KEY (CommentId, PostId),
    FOREIGN KEY (PostId) REFERENCES reddit_community.post(PostId) ON DELETE CASCADE,
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE,
    FOREIGN KEY (Parentcommentid) REFERENCES reddit_community.comment(CommentId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.message(--
    MessageId SERIAL,
    SenderId INT NOT NULL,
    ReceiverId INT NOT NULL,
    MessageTime TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Content TEXT NOT NULL,
    FilePath VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (MessageId, SenderId, ReceiverId),
    FOREIGN KEY (SenderId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE,
    FOREIGN KEY (ReceiverId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TYPE notification_type AS ENUM (
    'comment',
    'message'
);

CREATE TYPE notification_status AS ENUM (
    'unread',
    'read',
    'archived'
);

CREATE TABLE reddit_community.notification(
    NotificationId SERIAL,
    NotifierId INT NOT NULL,
    ActorId INT NOT NULL,
    entity_type notification_type NOT NULL,
    entity_id INT NOT NULL,
    NotificationStatus notification_status NOT NULL DEFAULT 'unread',
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (NotificationId, NotifierId, ActorId),
    FOREIGN KEY (NotifierId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE,
    FOREIGN KEY (ActorId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.vote(--
    VoteId SERIAL,
    UserId INT NOT NULL,
    VoteType VARCHAR(10) NOT NULL CHECK (VoteType IN ('upvote', 'downvote')),
    PRIMARY KEY (VoteId, UserId),
    UNIQUE (VoteId),
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.vote_on(--
    VoteId INT NOT NULL,
    CommentId INT DEFAULT NULL,
    PostId INT DEFAULT NULL,
    FOREIGN KEY (VoteId) REFERENCES reddit_community.vote(VoteId) ON DELETE CASCADE,
    FOREIGN KEY (CommentId) REFERENCES reddit_community.comment(CommentId) ON DELETE CASCADE,
    FOREIGN KEY (PostId) REFERENCES reddit_community.post(PostId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.moderator(--
    SubredditId INT NOT NULL,
    UserId INT NOT NULL,
    -- Role VARCHAR(50) NOT NULL CHECK (Role IN ('admin', 'moderator')),
    PRIMARY KEY (SubredditId, UserId),
    FOREIGN KEY (SubredditId) REFERENCES reddit_community.subreddit(SubredditId) ON DELETE CASCADE,
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.topic( --
    TopicId SERIAL PRIMARY KEY,
    TopicName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE reddit_community.belong( -- Objective: Analyze the topic of the subreddit
    TopicId INT NOT NULL,
    SubredditId INT NOT NULL,
    PRIMARY KEY (TopicId, SubredditId),
    FOREIGN KEY (TopicId) REFERENCES reddit_community.topic(TopicId) ON DELETE CASCADE,
    FOREIGN KEY (SubredditId) REFERENCES reddit_community.subreddit(SubredditId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.report(--
    ReportId SERIAL PRIMARY KEY,
    ReporterId INT NOT NULL,
    Content TEXT NOT NULL,
    ReportDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Status VARCHAR(50) NOT NULL CHECK (Status IN ('pending', 'resolved', 'rejected')) DEFAULT 'pending',
    FOREIGN KEY (ReporterId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.report_post(--
    ReportId INT NOT NULL PRIMARY KEY,
    PostId INT NOT NULL,
    Reason TEXT NOT NULL,
    FOREIGN KEY (ReportId) REFERENCES reddit_community.report(ReportId) ON DELETE CASCADE,
    FOREIGN KEY (PostId) REFERENCES reddit_community.post(PostId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.report_user( --
    ReportId INT NOT NULL PRIMARY KEY,
    UserReportedId INT NOT NULL,
    FOREIGN KEY (ReportId) REFERENCES reddit_community.report(ReportId) ON DELETE CASCADE, 
    FOREIGN KEY (UserReportedId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE
);

CREATE TABLE reddit_community.report_comment(--
    ReportId INT NOT NULL PRIMARY KEY,
    CommentId INT NOT NULL,
    Sentiment TEXT NOT NULL CHECK (Sentiment IN ('positive', 'negative', 'neutral')),
    FOREIGN KEY (ReportId) REFERENCES reddit_community.report(ReportId) ON DELETE CASCADE,
    FOREIGN KEY (CommentId) REFERENCES reddit_community.comment(CommentId) ON DELETE CASCADE
);
CREATE TABLE reddit_community.subscriber(
    UserId INT NOT NULL,
    SubredditId INT NOT NULL,
    PRIMARY KEY (UserId, SubredditId),
    FOREIGN KEY (UserId) REFERENCES reddit_community.user(UserId) ON DELETE CASCADE,
    FOREIGN KEY (SubredditId) REFERENCES reddit_community.subreddit(SubredditId) ON DELETE CASCADE
);