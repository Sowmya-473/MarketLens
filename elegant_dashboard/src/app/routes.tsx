import { createBrowserRouter } from "react-router";
import { RootLayout } from "./components/RootLayout";
import { Overview } from "./components/pages/Overview";
import { NewsFeed } from "./components/pages/NewsFeed";
import { SentimentTrends } from "./components/pages/SentimentTrends";
import { Predictions } from "./components/pages/Predictions";
import { TryItYourself } from "./components/pages/TryItYourself";

export const router = createBrowserRouter([
  {
    path: "/",
    Component: RootLayout,
    children: [
      { index: true, Component: Overview },
      { path: "news-feed", Component: NewsFeed },
      { path: "sentiment-trends", Component: SentimentTrends },
      { path: "predictions", Component: Predictions },
      { path: "try-it-yourself", Component: TryItYourself },
    ],
  },
]);
