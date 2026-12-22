/** @format */

import { legacy_createStore as createStore, applyMiddleware } from "redux";
import thunk from "redux-thunk";

import { combineReducers } from "redux";
import CommentDataReducer from "./commentDataReducer";
import YoutubeLinkReducer from "./youtubeLinkReducer";
import ModalReducer from "./modalReducer";
import TextReducer from "./textReducer";
const combinedReducers = combineReducers({
  CommentDataReducer,
  ModalReducer,
  YoutubeLinkReducer,
  TextReducer,
});

const store = createStore(combinedReducers, applyMiddleware(thunk));

// Get the root state type from the root reducer
export type RootState = ReturnType<typeof combinedReducers>;

export default store;
