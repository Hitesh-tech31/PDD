import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { reviewService } from '../services/reviewService';
import { useToast } from '../context/ToastContext';
import { COLORS } from '../theme/colors';
import { REVIEW_TAGS } from '../utils/constants';
import { extractErrorMessage } from '../utils/formatters';
import { Button, ErrorBanner, Input, ModalShell } from './UI';

export function ReviewModal({ visible, request, onClose, onSubmitted }) {
  const toast = useToast();
  const [rating, setRating] = useState(5);
  const [tags, setTags] = useState([]);
  const [comment, setComment] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (visible) {
      setRating(5);
      setTags([]);
      setComment('');
      setError('');
    }
  }, [visible]);

  if (!request) return null;
  const targetName = request.viewer_role === 'lender' ? request.borrower?.name : request.lender?.name;

  const toggleTag = (tag) => {
    setTags((prev) => (prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]));
  };

  const submit = async () => {
    setError('');
    setLoading(true);
    try {
      await reviewService.create({
        request_id: request.id,
        rating,
        tags,
        comment: comment.trim() || undefined,
      });
      toast.success('Thanks for rating this exchange!');
      onSubmitted?.();
      onClose?.();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalShell
      visible={visible}
      onClose={onClose}
      title={`Rate ${targetName || 'Exchange'}`}
      subtitle={request.charger?.title}
    >
      <ErrorBanner message={error} />
      <View style={styles.stars}>
        {[1, 2, 3, 4, 5].map((s) => (
          <TouchableOpacity key={s} onPress={() => setRating(s)}>
            <Ionicons
              name={s <= rating ? 'star' : 'star-outline'}
              size={36}
              color={s <= rating ? COLORS.amber : COLORS.slate200}
            />
          </TouchableOpacity>
        ))}
      </View>

      <Text style={styles.label}>Quick Tags</Text>
      <View style={styles.tags}>
        {REVIEW_TAGS.map((tag) => {
          const active = tags.includes(tag);
          return (
            <TouchableOpacity
              key={tag}
              onPress={() => toggleTag(tag)}
              style={[styles.tag, active && styles.tagActive]}
            >
              <Text style={[styles.tagText, active && styles.tagTextActive]}>{tag}</Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <Input
        label="Comment (Optional)"
        placeholder="How was the handover and charging speed?"
        value={comment}
        onChangeText={setComment}
        multiline
        maxLength={500}
      />

      <Button title="Submit Review" onPress={submit} loading={loading} icon="star" />
    </ModalShell>
  );
}

const styles = StyleSheet.create({
  stars: { flexDirection: 'row', justifyContent: 'center', gap: 10, marginVertical: 14 },
  label: { fontSize: 12, fontWeight: '700', color: COLORS.slate700, marginBottom: 8 },
  tags: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 14 },
  tag: {
    borderWidth: 1,
    borderColor: COLORS.slate200,
    borderRadius: 99,
    paddingHorizontal: 12,
    paddingVertical: 6,
  },
  tagActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  tagText: { fontSize: 12, fontWeight: '600', color: COLORS.slate600 },
  tagTextActive: { color: COLORS.primaryDark, fontWeight: '700' },
});
