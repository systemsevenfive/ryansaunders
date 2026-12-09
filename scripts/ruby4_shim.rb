# Liquid 4.0.3 (pinned by github-pages) calls taint APIs removed in Ruby 3.2; GitHub's builder runs an older Ruby.
class Object
  def tainted? = false unless method_defined?(:tainted?)
  def taint = self unless method_defined?(:taint)
  def untaint = self unless method_defined?(:untaint)
end
