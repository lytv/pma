import Link from 'next/link';
import { Target, TrendingUp, Zap, Calendar } from 'lucide-react';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="max-w-6xl mx-auto px-4 py-16">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            PM Agent
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            AI-powered Product Management Assistant designed to automate routine PM tasks
            and provide data-driven insights using multi-agent architecture and RAG.
          </p>
          <div className="mt-8 flex justify-center gap-4">
            <Link
              href="/dashboard"
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              Go to Dashboard
            </Link>
            <Link
              href="/auth/login"
              className="px-6 py-3 bg-white text-blue-600 border border-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-medium"
            >
              Sign In
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
          <FeatureCard
            icon={<Target className="w-8 h-8 text-blue-600" />}
            title="User Stories"
            description="Convert feature ideas into formatted user stories with acceptance criteria"
          />
          <FeatureCard
            icon={<TrendingUp className="w-8 h-8 text-green-600" />}
            title="Prioritization"
            description="Score and rank backlog items using RICE, MoSCoW, and Kano frameworks"
          />
          <FeatureCard
            icon={<Zap className="w-8 h-8 text-purple-600" />}
            title="PRD Assistant"
            description="Generate structured Product Requirement Documents from rough requirements"
          />
          <FeatureCard
            icon={<Calendar className="w-8 h-8 text-orange-600" />}
            title="Roadmap Planning"
            description="Create and visualize product roadmaps with interactive Gantt charts"
          />
        </div>

        {/* Value Propositions */}
        <div className="bg-white rounded-2xl shadow-xl p-8 mb-16">
          <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            Why Choose PM Agent?
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <ValueProp
              title="80% Time Savings"
              description="Automate routine documentation tasks and focus on strategic work"
            />
            <ValueProp
              title="Data-Driven Decisions"
              description="Use proven frameworks like RICE and MoSCoW for objective prioritization"
            />
            <ValueProp
              title="Expert Guidance"
              description="Get AI-powered recommendations grounded in real-world PM methodologies"
            />
          </div>
        </div>

        {/* Footer */}
        <div className="text-center text-gray-500">
          <p>Built with FastAPI, Next.js, LangChain, and CrewAI</p>
          <p className="mt-2">Version 1.0.0</p>
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="bg-white rounded-xl shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="mb-4">{icon}</div>
      <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
      <p className="text-gray-600 text-sm">{description}</p>
    </div>
  );
}

function ValueProp({ title, description }: { title: string; description: string }) {
  return (
    <div className="text-center">
      <h3 className="text-lg font-semibold text-blue-600 mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}
