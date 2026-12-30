    // `mayHaveArrived`: the request broke off (network, or the visitor left
    // the page): the API may have the message, so the stored copy stays and
    // the next page looks for its answer. A refused message (an HTTP error)
    // is kept on this page only, for Retry.
    function markFailed(item, message, detail, mayHaveArrived) {
      item.pending = false;
      item.failed = true;
      item.error = message;
      item.detail = detail;
      if (!mayHaveArrived) {
        saveHistory();
      }
      announce(message);
      renderLog();
    }

    // After a 429 the send button and Retry wait for the API's Retry-After,
    // then come back by themselves.
    function holdSending(waitMs) {
      var wait = waitMs > 0 ? waitMs : RATE_LIMIT_DEFAULT_WAIT_MS;
      state.sendHeldUntil = Date.now() + wait;
      window.setTimeout(function () {
        updateSendButton();
        renderLog();
      }, wait + 50);
    }

    function isSendingHeld() {
      return Date.now() < state.sendHeldUntil;
    }

    function waitAfter(result) {
      if (result.status !== 429) {
        return 0;
      }
      return result.retryAfterMs > 0 ? result.retryAfterMs : RATE_LIMIT_DEFAULT_WAIT_MS;
    }

    // The chat cannot answer now (switched off, the assistant not live, the
    // API failing or out of reach): the business's phone is offered.
    function isOutage(statusCode) {
      return statusCode === 0 || statusCode === 404 || statusCode === 409 || statusCode >= 500;
    }

    function errorTextFor(statusCode) {
      // 404: unknown business or chat switched off; 409: assistant not live.
      if (statusCode === 404 || statusCode === 409) {
        return text("unavailable");
      }
      if (statusCode === 429) {
        return text("rateLimited");
      }
      if (statusCode === 413) {
        return text("tooLong");
      }
      return text("failed");
    }

    // Owners previewing the widget (data-preview) also see the API's reason.
    function previewDetail(result) {
      var message = result.body && typeof result.body.message === "string" ? result.body.message : "";
      return isPreview ? message : "";
    }

    function renderLog() {
      var wasAtEnd = log.scrollHeight - log.scrollTop - log.clientHeight < 40;
      while (log.firstChild) {
        log.removeChild(log.firstChild);
      }
      var greeting = configGreeting(config, state.language);
      log.appendChild(
        greeting
          ? messageRow("assistant", greeting.text, greeting.direction)
          : messageRow("assistant", text("greeting").split("{business}").join(config.business_name || ""))
      );
      state.history.forEach(function (item) {
        if (item.role === "notice") {
          var notice = el("p", "aw-notice");
          notice.textContent = text(item.key || "handedOff");
          log.appendChild(notice);
          // Waiting for the team (the assistant failed or gave no answer in
          // time, or a person was asked for): the business's phone too.
          var waitingContact = fallbackContact();
          if (waitingContact) {
            log.appendChild(waitingContact);
          }
          return;
        }
        var messageText = visibleReplyText(item, greeting, openingReply, config.business_name);
        var row = messageRow(item.role, messageText, item.direction, item.role === "staff" ? text("staff") : "");
        if (item.attachments && item.attachments.length) {
          appendFiles(row, item);
        }
        // Faded while on its way; once the API has it, the typing dots say
        // that the answer is coming.
        if (item === state.pendingItem) {
          row.className += " aw-pending";
        }
        log.appendChild(row);
        if (item.failed) {
          log.appendChild(errorRow(item));
          var fallback = item.isOutage ? fallbackContact() : null;
          if (fallback) {
            log.appendChild(fallback);
          }
        }
      });
      appendRating();
      if (typingRow) {
        log.appendChild(typingRow);
      }
      renderActions();
      if (wasAtEnd || state.isSending) {
        scrollToEnd();
      }
    }

    // A visitor message's photos (thumbnails while this page has them) and
    // voice messages, above its text.
    function appendFiles(row, item) {
      var files = el("div", "aw-files");
      item.attachments.forEach(function (attachment) {
        var url = state.mediaUrls[attachment.id];
        if (attachment.kind === "image" && url) {
          var image = el("img", "aw-thumb");
          image.src = url;
          image.alt = text("photo");
          files.appendChild(image);
        } else {
          files.appendChild(fileLabel(attachment));
        }
      });
      row.insertBefore(files, row.firstChild);
    }

    function fileLabel(attachment) {
      var label = el("span", "aw-file");
      label.appendChild(attachment.kind === "audio" ? micIcon() : photoIcon());
      var name = el("span", "");
      name.textContent =
        attachment.kind === "audio"
          ? text("voice") + (attachment.seconds ? " " + clock(attachment.seconds) : "")
          : text("photo");
      label.appendChild(name);
      return label;
    }

    function clock(seconds) {
      var whole = Math.max(0, Math.round(seconds));
      var rest = whole % 60;
      return Math.floor(whole / 60) + ":" + (rest < 10 ? "0" : "") + rest;
    }

    function errorRow(item) {
      var row = el("div", "aw-error");
      row.setAttribute("role", "alert");
      var message = el("span", "aw-error-text");
      message.textContent = item.error || text("failed");
      if (item.detail) {
        var detail = el("span", "aw-error-detail");
        detail.setAttribute("dir", "auto");
        detail.textContent = item.detail;
        message.appendChild(detail);
      }
      var retry = el("button", "aw-retry");
      retry.type = "button";
      retry.textContent = text("retry");
      retry.disabled = state.isSending || isSendingHeld();
      retry.addEventListener("click", function () {
        if (!state.isSending && !isSendingHeld()) {
          send(item);
          input.focus();
        }
      });
      row.appendChild(message);
      if (!item.cannotRetry) {
        row.appendChild(retry);
      }
      return row;
    }

    // "Other ways to reach us: Call +39 …", a tel: link to the business's
    // public phone (else the assistant's phone line); null when none is known.
    function fallbackContact() {
      var number = fallbackPhoneNumber();
      if (!number) {
        return null;
      }
      var row = el("p", "aw-fallback");
      row.appendChild(document.createTextNode(text("otherWays") + ": "));
      var link = el("a", "aw-contact aw-fallback-call");
      link.href = "tel:" + number;
      link.appendChild(phoneIcon());
      var name = el("span", "");
      name.textContent = text("call") + " " + number;
      link.appendChild(name);
      row.appendChild(link);
      return row;
    }

    function fallbackPhoneNumber() {
      if (typeof config.business_phone_number === "string" && PHONE_NUMBER_PATTERN.test(config.business_phone_number)) {
        return config.business_phone_number;
      }
      var links = Array.isArray(config.contact_links) ? config.contact_links : [];
      for (var index = 0; index < links.length; index += 1) {
        var url = links[index] && links[index].kind === "phone" ? String(links[index].url) : "";
        if (url.indexOf("tel:") === 0 && PHONE_NUMBER_PATTERN.test(url.slice(4))) {
          return url.slice(4);
        }
      }
      return "";
    }

    function showTyping(isTyping) {
      if (isTyping) {
        typingRow = el("div", "aw-typing");
        typingRow.title = text("typing");
        typingRow.appendChild(el("span", ""));
        typingRow.appendChild(el("span", ""));
        typingRow.appendChild(el("span", ""));
        announce(text("typing"));
        log.appendChild(typingRow);
        scrollToEnd();
      } else if (typingRow) {
        if (typingRow.parentNode) {
          typingRow.parentNode.removeChild(typingRow);
        }
        typingRow = null;
      }
    }

    function updateSendButton() {
      sendButton.disabled =
        state.isSending ||
        isSendingHeld() ||
        isUploading() ||
        (input.value.trim() === "" && readyUploads().length === 0);
    }

    function autoSize() {
      input.style.height = "auto";
      input.style.height = Math.min(input.scrollHeight + 2, 132) + "px";
    }

    function scrollToEnd() {
      log.scrollTop = log.scrollHeight;
    }

    function announce(message) {
      status.textContent = "";
      window.setTimeout(function () {
        status.textContent = message;
      }, 50);
    }

    function saveHistory() {
      if (state.history.length > MAX_STORED_MESSAGES * 2) {
        state.history.splice(0, state.history.length - MAX_STORED_MESSAGES * 2);
      }
      var stored = state.history
        .filter(function (item) {
          return !item.failed;
        })
        .slice(-MAX_STORED_MESSAGES)
        .map(function (item) {
          return {
            role: item.role,
            id: item.id,
            text: item.text,
            direction: item.direction,
            key: item.key,
            draft: item.draft === true ? true : undefined,
            choices: item.choices && item.choices.length ? item.choices : undefined,
            attachments: item.attachments && item.attachments.length ? readAttachments(item.attachments) : undefined,
            invitesRating: item.invitesRating === true ? true : undefined,
            pending: item.pending === true ? true : undefined,
            sentAt: item.pending === true ? item.sentAt : undefined
          };
        });
      // Remembered so this tab does not take its own write for another tab's.
      state.storedHistory = JSON.stringify(stored);
      storageSet(conversationStorageOrNull(), storagePrefix + "history", state.storedHistory);
      storageSet(conversationStorageOrNull(), storagePrefix + "history-at", String(Date.now()));
    }

    function text(key) {
      return translate(state.language, key);
    }
  }

